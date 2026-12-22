// Runs the maker's own loss code (Apache-2.0, vendor/moteus fw/fet_thermal_model.h) for tests/test_ripple.py.
// Usage: fet_check <c1|n1|x1> <pwm_hz> <bus_V> <amps> <junction_C>; prints conduction+switching watts of six FETs.
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include "fw/fet_thermal_model.h"
using namespace moteus;
int main(int n, char** a) {
  if (n != 6) return 2;
  FetThermalParams p; GateDriveCurrents g; float shunt = .0005f;
  // constants: fw/moteus_hw.cc:440-660; zero-coupling network filled with harmless values
  if (!strcmp(a[1], "c1")) { p.rds_on_25C_ohm=.0147f; p.rds_on_tempco_per_C=.0073f; p.gate_switch_charge_coulomb=5.5e-9f; p.switching_loss_scale=.4353f; p.r_extra_ohm=.001598f; p.switching_energy_J_per_V=1.1e-7f; p.switching_energy_J_per_V_A=0; p.switching_energy_J_per_A2=6.989e-8f; p.deadtime_diode_V_s=1.849e-7f; g={.06f,.02f,.06f,.02f}; shunt=.002f; }
  else if (!strcmp(a[1], "n1")) { p.rds_on_25C_ohm=.0019f; p.rds_on_tempco_per_C=.0053f; p.gate_switch_charge_coulomb=2.8e-8f; p.switching_loss_scale=.5247f; p.r_extra_ohm=.001761f; p.switching_energy_J_per_V=3.79e-7f; p.switching_energy_J_per_V_A=2.669e-9f; p.switching_energy_J_per_A2=3.929e-8f; p.deadtime_diode_V_s=9.453e-8f; g={.15f,.20f,.15f,.10f}; }
  else { p.rds_on_25C_ohm=1.06e-3f; p.rds_on_tempco_per_C=.0064f; p.gate_switch_charge_coulomb=60e-9f; p.switching_loss_scale=.4194f; p.r_extra_ohm=.000605f; p.switching_energy_J_per_V=4.51e-7f; p.switching_energy_J_per_V_A=1.63e-8f; p.switching_energy_J_per_A2=1.834e-8f; p.deadtime_diode_V_s=7e-7f; p.hard_switching_per_Hz=4e-6f; g={.30f,.20f,.85f,1.20f}; }
  for (int i = 0; i < 6; i++) { p.r_junction_pad_C_per_W[i]=5; p.tau_junction_pad_s[i]=.2f; p.g_pad_thermistor_W_per_K[i]=.1f; p.g_pad_ambient_W_per_K[i]=.01f; }
  p.c_pad_J_per_K=.5f; p.c_thermistor_J_per_K=.5f; p.c_board_J_per_K=.5f; p.g_thermistor_board_W_per_K=.01f; p.g_thermistor_ambient_W_per_K=.01f; p.g_board_ambient_W_per_K=.01f; p.thermistor_lag_s=.02f;
  FetThermalModel m; FetThermalModel::Inputs in; FetThermalStatus out;
  in.averaged = true; in.current_amplitude_A = atof(a[4]); in.pwm_rate_hz = atof(a[2]); in.bus_V = atof(a[3]);
  in.thermistor_C = atof(a[5]); in.hot_start = false; in.gate = g; in.shunt_ohm = shunt; in.dt_s = 1e-3f;
  m.Update(p, in, &out);
  double s = 0; for (float w : out.loss_W) s += w;
  printf("%d %.6f\n", out.enabled, s);
}
