"""usb3 的行为测试台：PIPE PHY 链路训练 (RxDetect -> Polling -> U0)、16-bit 加扰/解扰、包收发与 CRC-16 校验、IRQ_SET。"""
import json
import pathlib
import sys

out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
out.mkdir(parents=True, exist_ok=True)
cfg = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
label = cfg.get("label", "")
k = cfg.get("knobs", {})
fd = int(k.get("fifoDepth", 8))
mode = k.get("mode", "device")
scrambler = bool(k.get("scrambler", True))
gen = k.get("gen", "gen1")
cap_val = (int(gen == "gen2") << 2) | (int(scrambler) << 1) | int(mode == "host")
ver_val = 0x00030100 if gen == "gen2" else 0x00030000

txt = f'''package Usb3{label}Tb;

import StmtFSM::*;
import RegIf::*;
import Usb3::*;

(* synthesize *)
module mkUsb3{label}Tb(Empty);
  Usb3Ifc#(8, 32, {fd}) dut <- mkUsb3(Usb3Cfg {{
    mode: "{mode}",
    scrambler: {str(scrambler).title()},
    gen: "{gen}"
  }});

  rule pipe_loop;
    dut.pipe.phy(dut.pipe.tx_data, dut.pipe.tx_datak, pack(dut.pipe.tx_elecidle == 0), dut.pipe.tx_elecidle, 1);
  endrule

  Reg#(Bit#(32)) rv  <- mkReg(0);
  Reg#(Bool)     bad <- mkReg(False);
  Reg#(Bit#(32)) cyc <- mkReg(0);

  function Action wr(Bit#(8) a, Bit#(32) v) = action
    let _ <- dut.regs.access(RegReq {{ addr: a, write: True, wdata: v, wstrb: 4'hF }});
  endaction;
  function Action rd(Bit#(8) a) = action
    let x <- dut.regs.access(RegReq {{ addr: a, write: False, wdata: 0, wstrb: 4'hF }});
    rv <= x.rdata;
  endaction;
  function Action chk(String what, Bit#(32) got, Bit#(32) want) = action
    if (got != want) begin
      $display("FAIL %s: got %08h want %08h", what, got, want);
      bad <= True;
    end
  endaction;

  Stmt test = seq
    rd(8'hF4); chk("arch_id", rv, 32'h0600_0031);
    rd(8'hF8); chk("cap", rv, 32'h{cap_val:08X});
    rd(8'hFC); chk("version", rv, 32'h{ver_val:08X});

    // Enable link + scrambler + irq_en
    wr(8'h00, 32'h0000_000B);
    rd(8'h14);
    while ((rv & 8) == 0) action
      rd(8'h14);
    endaction
    chk("link_up", (rv >> 3) & 1, 1);
    wr(8'h14, 32'h0000_0180);

    // Send USB3 packet over PIPE (loopback through pipe_loop)
    wr(8'h04, 32'hA1B2_C3D4);
    wr(8'h08, 32'hDEAD_BEEF);
    wr(8'h00, 32'h0000_001B); // tx_send=1

    rd(8'h14);
    while ((rv & 32'h80) == 0) action
      rd(8'h14);
    endaction
    chk("rx_valid", (rv >> 5) & 1, 1);
    chk("crc_ok", (rv >> 6) & 1, 1);

    rd(8'h0C); chk("rx_hdr", rv, 32'hA1B2_C3D4);
    rd(8'h10); chk("rx_data", rv, 32'hDEAD_BEEF);

    // IRQ_SET test
    wr(8'h14, 32'h0000_0180);
    chk("irq low", zeroExtend(pack(dut.irq)), 0);
    wr(8'h18, 1);
    delay(1);
    chk("irq high", zeroExtend(pack(dut.irq)), 1);
    wr(8'h14, 32'h0000_0180);
    chk("irq cleared", zeroExtend(pack(dut.irq)), 0);
  endseq;

  FSM fsm <- mkFSM(test);
  Reg#(Bool) started <- mkReg(False);

  rule go (!started);
    started <= True;
    fsm.start;
  endrule

  rule tick;
    cyc <= cyc + 1;
    if (cyc > 50000) begin
      $display("TIMEOUT");
      $finish(1);
    end
  endrule

  rule fin (started && fsm.done);
    if (bad) $display("FAILED");
    else $display("PASS usb3 fd={fd} mode={mode} scrambler={scrambler} gen={gen}");
    $finish(bad ? 1 : 0);
  endrule
endmodule

endpackage
'''
(out / f"Usb3{label}Tb.bsv").write_text(txt, encoding="utf-8")
print(f"  usb3 行为测试台就位：fd={fd} mode={mode} scrambler={scrambler} gen={gen}")
