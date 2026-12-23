/* The pins and peripherals of the stop board's processor, STM32G474VE (100 pins), around stopboard.c. SPDX-License-Identifier: MIT
 * One loop, NO interrupts: a timer flag starts each step, and the bus is emptied while waiting for it. So nothing can break in, and the longest step is the longest path.
 * Register names come from ST's device header (BSD-3-Clause, not copied here). RM = RM0440 Rev 9. Pins: ../pins.csv. NEVER RUN ON HARDWARE. */
#include "stm32g474xx.h"
#include "stopboard.h"
#define SPIN 40000u                          /* no wait is longer than this many looks. A part that does not answer in time leaves the board stopped */
#define EACH(i, n) for (uint32_t i = 0; i < (n); ++i)
extern uint32_t _sidata, _sdata, _edata, _sbss, _ebss, _estack;
static sb board; static sb_raw raw; static sb_out out;
volatile uint32_t sb_steps, sb_late, sb_where;                                              /* for a person with a debugger, and for the emulator */
static FDCAN_GlobalTypeDef *const BUS[3] = {FDCAN1, FDCAN2, FDCAN3}; static TIM_TypeDef *const ANGLE[SB_JOINTS] = {TIM3, TIM4, TIM1, TIM8}; static ADC_TypeDef *const ADCS[3] = {ADC1, ADC2, ADC3};
#define RAM(bus) ((volatile uint32_t *)(SRAMCAN_BASE + 0x350u * (bus)))                     /* RM table 409: 0x350 bytes each; reception FIFO 0 at 0x0b0, transmit buffers at 0x278 */

static void pin(GPIO_TypeDef *p, uint32_t n, uint32_t mode, uint32_t af, uint32_t pull) {    /* mode 0 in, 1 out, 2 alternate, 3 analog. RM 9.4 */
  p->PUPDR = (p->PUPDR & ~(3u << 2 * n)) | pull << 2 * n; p->AFR[n >> 3] = (p->AFR[n >> 3] & ~(15u << 4 * (n & 7))) | af << 4 * (n & 7); p->MODER = (p->MODER & ~(3u << 2 * n)) | mode << 2 * n;
}
static int wait(volatile const uint32_t *r, uint32_t mask, uint32_t want) { EACH(i, SPIN) { if ((*r & mask) == want) { return 1; } } return 0; }

static int clocks(void) {                                                                   /* 24 MHz crystal / 6 x 85 / 2 = 170 MHz. RM 6.1.5 boost mode, table 9: 4 wait states */
  RCC->APB1ENR1 |= RCC_APB1ENR1_PWREN; (void)RCC->APB1ENR1; PWR->CR5 &= ~PWR_CR5_R1MODE; FLASH->ACR = FLASH_ACR_LATENCY_4WS | FLASH_ACR_ICEN | FLASH_ACR_DCEN | FLASH_ACR_PRFTEN;
  if (!wait(&FLASH->ACR, FLASH_ACR_LATENCY, FLASH_ACR_LATENCY_4WS)) { return 0; }
  RCC->CR |= RCC_CR_HSEON; if (!wait(&RCC->CR, RCC_CR_HSERDY, RCC_CR_HSERDY)) { return 0; }
  RCC->PLLCFGR = RCC_PLLCFGR_PLLSRC_HSE | (6u - 1) << RCC_PLLCFGR_PLLM_Pos | 85u << RCC_PLLCFGR_PLLN_Pos | RCC_PLLCFGR_PLLREN; RCC->CR |= RCC_CR_PLLON; if (!wait(&RCC->CR, RCC_CR_PLLRDY, RCC_CR_PLLRDY)) { return 0; }
  RCC->CFGR = RCC_CFGR_HPRE_DIV2 | RCC_CFGR_SW_PLL; if (!wait(&RCC->CFGR, RCC_CFGR_SWS, RCC_CFGR_SWS_PLL)) { return 0; }
  EACH(i, 200) { __NOP(); } RCC->CFGR = RCC_CFGR_SW_PLL;                                    /* above 150 MHz the bus must pause at half speed for 1 us. RM 7.2.7 */
  RCC->CCIPR = RCC_CCIPR_FDCANSEL_1 | RCC_CCIPR_ADC12SEL_1 | RCC_CCIPR_ADC345SEL_1;          /* bus from PCLK, converters from the system clock */
  RCC->AHB2ENR |= RCC_AHB2ENR_GPIOAEN | RCC_AHB2ENR_GPIOBEN | RCC_AHB2ENR_GPIOCEN | RCC_AHB2ENR_GPIODEN | RCC_AHB2ENR_GPIOEEN | RCC_AHB2ENR_ADC12EN | RCC_AHB2ENR_ADC345EN;
  RCC->APB1ENR1 |= RCC_APB1ENR1_TIM2EN | RCC_APB1ENR1_TIM3EN | RCC_APB1ENR1_TIM4EN | RCC_APB1ENR1_TIM6EN | RCC_APB1ENR1_FDCANEN; RCC->APB2ENR |= RCC_APB2ENR_TIM1EN | RCC_APB2ENR_TIM8EN | RCC_APB2ENR_TIM15EN | RCC_APB2ENR_TIM16EN | RCC_APB2ENR_TIM17EN; (void)RCC->APB2ENR; return 1;
}
static void pins(void) {
  GPIOD->ODR = 0; GPIOE->ODR = 0;                                                           /* every order low: brakes closed, drives in reset, supply off. Outside pull-downs say the same until here */
  EACH(n, 16) { pin(GPIOD, n, 1, 0, 0); }                                                   /* PD0-3 second reset, 4-7 permit, 8-11 stop wire, 12-15 brake minus */
  EACH(n, 5) { pin(GPIOE, n, 1, 0, 0); }                                                    /* PE0 alive, 1 start, 2 precharge, 3 branch, 4 contactor */
  pin(GPIOE, 5, 0, 0, 2); pin(GPIOE, 6, 0, 0, 2);                                            /* start button: PE5 high while pressed, PE6 high while not */
  for (uint32_t n = 7; n < 12; ++n) { pin(GPIOC, n, 0, 0, 2); }                              /* PC7 run, 8 and 9 delays, 10 button loop, 11 clamp gate. Pulled low: a broken wire reads "not running" and "pressed" */
  EACH(n, 4) { pin(GPIOA, n, 2, 1, 2); }                                                    /* PA0-3 health pulses, TIM2 */
  pin(GPIOC, 6, 2, 2, 2); pin(GPIOB, 6, 2, 2, 2); pin(GPIOA, 8, 2, 6, 2); pin(GPIOA, 15, 2, 2, 2);                           /* angles: TIM3, TIM4, TIM1, TIM8 */
  pin(GPIOA, 6, 2, 1, 2); pin(GPIOA, 7, 2, 1, 2); pin(GPIOB, 14, 2, 1, 2); pin(GPIOB, 15, 2, 1, 2);                          /* brake plus: TIM16, TIM17, TIM15 twice */
  pin(GPIOA, 11, 2, 9, 0); pin(GPIOA, 12, 2, 9, 0); pin(GPIOB, 12, 2, 9, 0); pin(GPIOB, 13, 2, 9, 0); pin(GPIOB, 3, 2, 11, 0); pin(GPIOB, 4, 2, 11, 0);      /* buses 1 to 3 */
  EACH(n, 6) { pin(GPIOC, n, 3, 0, 0); } pin(GPIOB, 0, 3, 0, 0); pin(GPIOB, 1, 3, 0, 0); pin(GPIOB, 2, 3, 0, 0); pin(GPIOB, 11, 3, 0, 0); pin(GPIOA, 4, 3, 0, 0); pin(GPIOA, 5, 3, 0, 0);
  for (uint32_t n = 7; n < 11; ++n) { pin(GPIOE, n, 3, 0, 0); }
}
/* PWM mode 1, and the compare register takes effect at once. With preload (bit 3) an order to close a brake waited for the end of the 5 ms period. RM 31.7.7 and 31.8.6, OC1PE */
#ifdef SB_OLD_PRELOAD
#define COIL_MODE 0x68u
#else
#define COIL_MODE 0x60u
#endif
static void timers(void) {
  TIM2->PSC = 170 - 1; TIM2->ARR = 0xffffffffu; TIM2->CCMR1 = 0x3131; TIM2->CCMR2 = 0x3131; TIM2->CCER = 0xbbbb; TIM2->EGR = 1; TIM2->SR = 0; TIM2->CR1 = 1;     /* 1 MHz, four captures on both edges, filter 8 clocks. RM 30.4.6 */
  EACH(i, SB_JOINTS) { TIM_TypeDef *t = ANGLE[i]; t->PSC = 4 - 1; t->ARR = 0xffff; t->CCMR1 = 0x3231; t->CCER = 0x0031; t->SMCR = 5u << 4 | 4u; t->EGR = 1; t->SR = 0; t->CR1 = 1; }      /* 42.5 MHz, pulse measurement: RM 30.4.8 */
  TIM_TypeDef *const coil[3] = {TIM15, TIM16, TIM17};
  EACH(i, 3) { TIM_TypeDef *t = coil[i]; t->PSC = 170 - 1; t->ARR = 5000 - 1; t->CCMR1 = i ? COIL_MODE : COIL_MODE << 8 | COIL_MODE; t->CCER = i ? 1 : 0x11; t->CCR1 = 0; if (!i) { t->CCR2 = 0; } t->BDTR = TIM_BDTR_MOE; t->EGR = 1; t->CR1 = 1; }      /* 200 Hz */
  TIM6->PSC = 170 - 1; TIM6->ARR = 500 - 1; TIM6->EGR = 1; TIM6->SR = 0; TIM6->CR1 = 1;      /* the step: 0.5 ms */
}
static int converters(void) {
  /* 47.5 + 12.5 clocks at 42.5 MHz: 1.4 us each, six in a row at most. Order: brake current of joints 0-3, branch volts, branch amps | reset lead 0-3, 24 V, 12 V | drive 3.3 V 0-3 */
  static const uint8_t ch[3][6] = {{6, 7, 8, 9, 15, 12}, {5, 11, 17, 13, 12, 14}, {4, 6, 2, 14, 0, 0}}; static const uint8_t n[3] = {6, 6, 4};
  ADC12_COMMON->CCR = 3u << ADC_CCR_CKMODE_Pos; ADC345_COMMON->CCR = 3u << ADC_CCR_CKMODE_Pos;                             /* bus clock / 4 */
  EACH(k, 3) { ADC_TypeDef *a = ADCS[k]; a->CR = 0; a->CR = ADC_CR_ADVREGEN; }
  EACH(i, 4000) { __NOP(); }                                                                /* regulator start-up: over 20 us */
  EACH(k, 3) {
    ADC_TypeDef *a = ADCS[k]; a->CR |= ADC_CR_ADCAL; if (!wait(&a->CR, ADC_CR_ADCAL, 0)) { return 0; } EACH(i, 40) { __NOP(); }
    uint32_t s1 = 0, s2 = 0; EACH(i, 6) { const uint32_t c = ch[k][i]; if (c < 10) { s1 |= 4u << 3 * c; } else { s2 |= 4u << 3 * (c - 10); } } a->SMPR1 = s1; a->SMPR2 = s2;
    a->SQR1 = (uint32_t)(n[k] - 1) | (uint32_t)ch[k][0] << 6 | (uint32_t)ch[k][1] << 12 | (uint32_t)ch[k][2] << 18 | (uint32_t)ch[k][3] << 24; a->SQR2 = (uint32_t)ch[k][4] | (uint32_t)ch[k][5] << 6;
    a->ISR = ADC_ISR_ADRDY; a->CR |= ADC_CR_ADEN; if (!wait(&a->ISR, ADC_ISR_ADRDY, ADC_ISR_ADRDY)) { return 0; }
  }
  return 1;
}
static int buses(void) {
  EACH(k, 3) {
    FDCAN_GlobalTypeDef *c = BUS[k]; c->CCCR |= FDCAN_CCCR_INIT; if (!wait(&c->CCCR, FDCAN_CCCR_INIT, FDCAN_CCCR_INIT)) { return 0; } c->CCCR |= FDCAN_CCCR_CCE; c->CCCR |= FDCAN_CCCR_FDOE | FDCAN_CCCR_BRSE;
    c->NBTP = (17u - 1) << FDCAN_NBTP_NSJW_Pos | (2u - 1) << FDCAN_NBTP_NBRP_Pos | (67u - 1) << FDCAN_NBTP_NTSEG1_Pos | (17u - 1) << FDCAN_NBTP_NTSEG2_Pos;                 /* 170 MHz / 2 / 85 = 1 Mbit/s */
    c->DBTP = (8u - 1) << FDCAN_DBTP_DSJW_Pos | 0u << FDCAN_DBTP_DBRP_Pos | (25u - 1) << FDCAN_DBTP_DTSEG1_Pos | (8u - 1) << FDCAN_DBTP_DTSEG2_Pos;                     /* / 34 = 5 Mbit/s */
    c->RXGFC = 0; EACH(i, 0x350 / 4) { RAM(k)[i] = 0; }                                      /* no filters: everything goes into FIFO 0 */
    c->CCCR &= ~FDCAN_CCCR_INIT; if (!wait(&c->CCCR, FDCAN_CCCR_INIT, 0)) { return 0; }
  }
  return 1;
}

/* Between steps: at most three frames a bus and a call */
static void listen(void) {
  static const uint8_t size[16] = {0, 1, 2, 3, 4, 5, 6, 7, 8, 12, 16, 20, 24, 32, 48, 64};
  EACH(k, 3) EACH(turn, 3) {
    const uint32_t s = BUS[k]->RXF0S; if (!(s & FDCAN_RXF0S_F0FL)) { break; }
    if (s & FDCAN_RXF0S_RF0L) { BUS[k]->IR = FDCAN_IR_RF0L; if (raw.lost < 255) { ++raw.lost; } }
    const uint32_t g = (s & FDCAN_RXF0S_F0GI) >> FDCAN_RXF0S_F0GI_Pos; volatile const uint32_t *e = RAM(k) + 0x0b0 / 4 + 18 * g; const uint32_t a = e[0], b = e[1];      /* RM table 411. 18 words an element */
    if (raw.n < SB_FRAMES) {
      sb_frame *f = &raw.f[raw.n++]; f->us = TIM2->CNT; f->id = a & 1u << 30 ? a & 0x1fffffffu : a >> 18 & 0x7ffu; f->len = size[b >> 16 & 15];
      EACH(i, f->len / 4u + (f->len % 4u != 0)) { const uint32_t w = e[2 + i]; f->d[4 * i] = (uint8_t)w; f->d[4 * i + 1] = (uint8_t)(w >> 8); f->d[4 * i + 2] = (uint8_t)(w >> 16); f->d[4 * i + 3] = (uint8_t)(w >> 24); }
    } else if (raw.lost < 255) { ++raw.lost; }
    BUS[k]->RXF0A = g;
  }
}
static void look(void) {
  uint16_t v[3][6]; uint32_t n[3] = {0, 0, 0}; static const uint8_t want[3] = {6, 6, 4}; EACH(k, 3) EACH(i, 6) { v[k][i] = 0; }      /* a converter that says nothing reads 0 V everywhere, and that stops the joint */
  EACH(k, 3) { ADCS[k]->CR |= ADC_CR_ADSTART; }
  raw.now_us = TIM2->CNT; const uint32_t seen = TIM2->SR; TIM2->SR = ~(seen & 0x1eu); const uint32_t in = GPIOC->IDR >> 7;
  raw.pins = (uint8_t)((in & 31u) | (GPIOE->IDR >> 5 & 3u) << 5);
  volatile const uint32_t *const cap = &TIM2->CCR1;
  EACH(i, SB_JOINTS) {
    sb_raw_joint *j = &raw.j[i]; j->edge_new = (uint16_t)(seen >> (i + 1) & 1u); j->edge_us = cap[i];
    TIM_TypeDef *t = ANGLE[i]; const uint32_t s = t->SR; j->ang_new = (uint16_t)(s >> 6 & 1u); t->SR = ~(s & 0x40u);      /* the trigger flag. The capture flag would be lost when an edge comes between these lines: reading CCR1 clears it (RM 30.5.5) */
    j->ang_period = (uint16_t)t->CCR1; j->ang_high = (uint16_t)t->CCR2;
  }
  EACH(turn, 600) {
    EACH(k, 3) { if (n[k] < want[k] && (ADCS[k]->ISR & ADC_ISR_EOC)) { v[k][n[k]++] = (uint16_t)ADCS[k]->DR; } }
    if (n[0] == want[0] && n[1] == want[1] && n[2] == want[2]) { break; }
  }
  EACH(i, SB_JOINTS) { raw.j[i].brake = v[0][i]; raw.j[i].reset = v[1][i]; raw.j[i].logic = v[2][i]; } raw.branch = v[0][4]; raw.amps = v[0][5]; raw.v24 = v[1][4]; raw.v12 = v[1][5];
}
static void act(void) {
  uint32_t d = 0; EACH(i, SB_JOINTS) { d |= (uint32_t)(out.reset[i] != 0) << i | (uint32_t)(out.permit[i] != 0) << (4 + i) | (uint32_t)(out.stop_ok[i] != 0) << (8 + i) | (uint32_t)(out.brake_lo[i] != 0) << (12 + i); }
  GPIOD->ODR = d; static const uint16_t duty[3] = {0, 1667, 5000};                           /* of 5000: off, a third, all the time */
  TIM16->CCR1 = duty[out.brake_hi[0] % 3]; TIM17->CCR1 = duty[out.brake_hi[1] % 3]; TIM15->CCR1 = duty[out.brake_hi[2] % 3]; TIM15->CCR2 = duty[out.brake_hi[3] % 3];
  GPIOE->ODR = (uint32_t)(out.alive != 0) | (uint32_t)(out.start != 0) << 1 | (uint32_t)(out.precharge != 0) << 2 | (uint32_t)(out.branch != 0) << 3 | (uint32_t)(out.drop != 0) << 4;
  if (out.answer && (FDCAN1->TXFQS & FDCAN_TXFQS_TFFL)) {                                    /* the only frame this board ever sends: plain CAN, 8 bytes, from its own number to the robot computer */
    const uint32_t p = (FDCAN1->TXFQS & FDCAN_TXFQS_TFQPI) >> FDCAN_TXFQS_TFQPI_Pos; volatile uint32_t *e = RAM(0) + 0x278 / 4 + 18 * p; e[0] = 1u << 30 | (uint32_t)sb_default.own_id << 8; e[1] = 8u << 16; e[2] = out.say[0]; e[3] = out.say[1]; FDCAN1->TXBAR = 1u << p;
  }
}
__attribute__((noreturn)) static void stay_stopped(void) { sb_where = 99; for (;;) { __NOP(); } }                              /* never feeds the alive timer: every pin still says stop */

int main(void) {
  sb_init(&board, &sb_default); sb_where = 1; if (!clocks()) { stay_stopped(); }
  sb_where = 2; pins(); timers(); sb_where = 3; if (!converters() || !buses()) { stay_stopped(); }
  IWDG->KR = 0xcccc; IWDG->KR = 0x5555; IWDG->PR = 0; IWDG->RLR = 40; IWDG->KR = 0xaaaa;       /* the processor's own watchdog: 5 ms of its 32 kHz clock / 4. RM 35 */
  sb_where = 4;
  for (;;) {
    while (!(TIM6->SR & 1u)) { listen(); }                                                   /* the only wait without a bound of its own. If TIM6 stops, the alive timer and IWDG run out */
    TIM6->SR = 0; sb_where = 5; look(); sb_step(&board, &raw, &out); act(); raw.n = 0; raw.lost = 0; IWDG->KR = 0xaaaa; ++sb_steps; if (TIM6->SR & 1u) { ++sb_late; } sb_where = 4;
  }
}

void Reset_Handler(void); void Fault_Handler(void);
void Fault_Handler(void) { stay_stopped(); }
void Reset_Handler(void) {
  SCB->CPACR |= 0xfu << 20; __DSB(); __ISB();                                                /* floating point on */
  for (uint32_t *s = &_sidata, *d = &_sdata; d < &_edata;) { *d++ = *s++; } for (uint32_t *d = &_sbss; d < &_ebss;) { *d++ = 0; } (void)main(); for (;;) { }
}
__attribute__((section(".vectors"), used)) static void (*const table[16 + 102])(void) = {[0] = (void (*)(void))(uintptr_t)&_estack, [1] = Reset_Handler, [2 ... 117] = Fault_Handler};
