// Local volatile evidence. Every output goes to the diagnostic side.
// Single synchronous read or write per clock. No storage on the drive bus.
`default_nettype none
module e_storage(
    input wire clk,
    input wire [13:0] address,
    input wire [15:0] value,
    input wire write,
    output reg [15:0] readback
);
`ifdef E_HUGE
    (* ram_style="huge" *)
`else
    (* ram_style="block" *)
`endif
    reg [15:0] bank [0:16383];
    always @(posedge clk)
        if(write) bank[address]<=value;
        else readback<=bank[address];
endmodule

module e_capture #(
    parameter [5:0] STRIDE=30
)(
    input wire clk,reset,identity,idle,rx,offer,
    input wire permission,eligible,proof,consent,hard_ok,
    input wire cs_n,bclk,driving,watching,trigger,sample,
    input wire [15:0] reason,
    input wire [11:0] violations,
    output wire tx,valid
);
    // One 96-bit request in cycles 16..111. One 288-bit response in
    // cycles 24..311 of the NEXT period. Both use MSB-first CRC-16.
    // ID comes on a separate supervised input, never from a request.
    function automatic [15:0] crc(input [15:0] prev,input dat);
        crc={prev[14:0],1'b0}^((prev[15]^dat)?16'h1021:16'b0);
    endfunction
    localparam [7:0] STATUS=1, START=2, READ=3, INCIDENT=4, CLEAR=5,
                     RUN=6, PAUSE=7, LIVE=8, REJECT=255;
    reg [8:0] tick;
    reg [31:0] session,slot;
    reg boot;
    always @(posedge clk)
        if(reset) begin
            boot<=1;slot<=0;tick<=0;session<=0;
        end else begin
            if(boot && tick<32)session<={session[30:0],identity};
            if(tick==399)begin
                boot<=0;slot<=slot+1'b1;tick<=0;
            end else tick<=tick+1'b1;
        end

    reg [79:0] cmd;
    reg [15:0] residue;
    reg present;
    wire [7:0] op=cmd[15:8];
    wire [7:0] index=cmd[7:0];
    reg authorized;
    reg [15:0] snapshot,events;
    always @(posedge clk)begin
        if(tick==15)begin residue<=16'hffff;present<=0;end
        if(tick>=16 && tick<=111)begin
            if(tick<=95)cmd<={cmd[78:0],rx};
            if(rx)present<=1;
            residue<=crc(residue,rx);
        end
        if(tick==200)
            authorized<=!boot && residue==0 && session!=0 &&
                        cmd[79:48]==session && cmd[47:32]==snapshot && cmd[31:16]==events;
    end

    // The copy taps the same two wires and incoming phase as e_reader.
    // The original receiver is unchanged. These are observation registers.
    reg [95:0] drive,second;
    reg [6:0] bits;
    reg saw,desync;
    reg [11:0] alarm;
    reg prior_permit;
    always @(posedge clk)begin
        if(tick==0)begin
            bits<=0;saw<=0;alarm<=0;
            desync<=!boot && !trigger;
        end
        if(!cs_n && bclk)begin
            drive<={drive[94:0],driving};
            second<={second[94:0],watching};
            bits<=bits+1'b1;
        end
        if(sample)begin
            alarm<=violations;saw<=1;
            if(tick!=318)desync<=1;
        end
    end
    reg [15:0] last,causes,first_cause,prior_reason;
    wire missed=desync || bits!=96 || !saw;
    // reason retains the first denial until requalification. Include a new
    // edge, never demand a restart to acknowledge evidence after a stop.
    wire [15:0] level={missed,3'b0,alarm} | (reason & ~prior_reason);
    wire [15:0] onset=level & ~last;
    wire incident=|onset;
    reg pinned,frozen,bank,stream,partial,short_history;
    reg [7:0] head,history,origin,extent;
    reg [5:0] remain,phase;
    reg [15:0] collisions;
    reg [31:0] lost,first_slot,mark;
    reg [7:0] live_step,live_at;
    wire collecting=|remain;
    wire available=!collecting && !frozen && !(&snapshot);
    wire manual=authorized && present && offer && op==START;
    wire new_mark=available && (incident || manual);
    wire clear=authorized && present && offer && op==CLEAR && frozen &&
          !(&events) && !(&snapshot) && idle && hard_ok && !permission &&
          !consent && level==0;
    wire take=phase==0 || incident || new_mark;
    wire due=stream && live_at==0;
    wire [7:0] before_mark=history>=149?8'd149:history;
    wire [15:0] status_bits={prior_permit,permission,eligible,proof,consent,hard_ok,
                             saw,missed,manual,new_mark,incident,phase==0,collecting,frozen,bank,pinned};
    wire [255:0] status_packet={session,slot,snapshot,events,first_slot,first_cause,causes,
                      mark,lost,collisions,extent,remain,2'b0};
    // The second status page keeps flags and configuration out of the event counters.
    wire [255:0] format_packet={session,slot,128'b0,origin,head,history,live_step,live_at,
                        2'b0,STRIDE,8'h01,short_history,partial,stream,pinned,frozen,bank,collecting,available};

    // READ addresses are bounded offsets in the one frozen bank.
    // A first incident also gets a fixed extra address away from both rings.
    reg [9:0] from,into;
    reg [255:0] payload,metadata;
    reg push,pin,return_mem;
    reg [7:0] kind,echo;
    always @(posedge clk)begin
        if(reset)begin
            first_slot<=0;first_cause<=0;prior_permit<=0;collisions<=0;
            prior_reason<=0;last<=0;causes<=0;events<=0;snapshot<=0;mark<=0;
            remain<=0;phase<=0;head<=0;history<=0;origin<=0;extent<=0;
            lost<=0;stream<=0;live_at<=0;live_step<=1;short_history<=0;partial<=0;
            bank<=0;frozen<=0;pinned<=0;push<=0;pin<=0;kind<=0;echo<=0;return_mem<=0;
        end else if(tick==328)begin
            prior_reason<=reason;last<=level;prior_permit<=permission;
            phase<=phase==0?STRIDE-1'b1:phase-1'b1;
            kind<=0;echo<=index;return_mem<=0;metadata<=0;
            push<=take;pin<=incident && !pinned;
            into<={1'b0,bank,head};
            payload<={slot,level,status_bits,drive,second};
            if(take)begin
                head<=head+1'b1;
                if(history<149)history<=history+1'b1;
                if(due)begin
                    live_at<=live_step-1'b1;
                    if(!offer || present)begin
                        if(!(&lost))lost<=lost+1'b1;
                    end else begin
                        kind<=LIVE;return_mem<=1;echo<=0;
                        from<={1'b0,bank,head};
                    end
                end else if(stream)live_at<=live_at-1'b1;
            end
            if(incident)begin
                if(!(&events))events<=events+1'b1;
                causes<=causes | level;
                if(!pinned)begin
                    first_cause<=level;first_slot<=slot;pinned<=1;
                end
            end
            if(new_mark)begin
                origin<=head-before_mark;
                extent<=before_mark+8'd51;
                short_history<=before_mark<149;partial<=missed;
                mark<=slot;snapshot<=snapshot+1'b1;
                remain<=50;
            end else begin
                if((incident || manual) && !(&collisions))collisions<=collisions+1'b1;
                if(collecting && missed)partial<=1;
                if(collecting && take)begin
                    remain<=remain-1'b1;
                    if(remain==1)begin
                        bank<=~bank;head<=0;history<=0;frozen<=1;
                    end
                end
            end
            // A damaged request may only cost a live delivery.
            if(present && offer)begin
                kind<=REJECT;
                if(authorized)case(op)
                    STATUS: if(index<=1)begin
                        kind<=STATUS;metadata<=index==0?status_packet:format_packet;
                    end
                    START: if(new_mark)kind<=START;
                    READ: if(frozen && index<extent)begin
                        kind<=READ;return_mem<=1;from<={1'b0,!bank,origin+index};
                    end
                    INCIDENT: if(pinned)begin
                        kind<=INCIDENT;return_mem<=1;from<=10'h200;
                    end
                    CLEAR: if(clear)begin
                        kind<=CLEAR;frozen<=0;pinned<=0;causes<=0;
                        first_slot<=0;first_cause<=0;partial<=0;short_history<=0;
                    end
                    RUN: if(index!=0)begin
                        kind<=RUN;stream<=1;live_at<=0;live_step<=index;
                    end
                    PAUSE: begin kind<=PAUSE;stream<=0;end
                    default: kind<=REJECT;
                endcase
                // Page zero can recover the current counters after a lost reply.
                if(!boot && op==STATUS && index==0 && session!=0 &&
                     cmd[79:48]==session && residue==0)begin
                    kind<=STATUS;metadata<=status_packet;
                end
            end
        end else if(tick>=352 && tick<384 && tick[0])
            payload<={payload[239:0],16'b0};
    end
    // One single-port RAM. Alternate writes to ring and first-event store.
    wire store=tick>=352 && tick<384;
    wire [13:0] address=store?{tick[0]?10'h200:into,tick[4:1]}:{from,tick[3:0]};
    wire [15:0] fetched;
    e_storage memory(.clk(clk),.address(address),.write(!reset && store && (tick[0]?pin:push)),
                     .value(payload[255:240]),.readback(fetched));
    reg [255:0] buffer_a;
    reg [271:0] shift;
    reg [15:0] checksum;
    assign valid=!reset && kind!=0 && tick>=24 && tick<312;
    assign tx=valid && (tick<296?shift[271]:checksum[15]);
    always @(posedge clk)begin
        if(tick>=1 && tick<=16)buffer_a<={buffer_a[239:0],fetched};
        if(tick==23)begin
            shift<={kind,echo,return_mem?buffer_a:metadata};
            checksum<=16'hffff;
        end else if(tick>=24 && tick<296)begin
            shift<={shift[270:0],1'b0};
            checksum<=crc(checksum,shift[271]);
        end else if(tick>=296 && tick<312)checksum<={checksum[14:0],1'b0};
    end
endmodule
`default_nettype wire
