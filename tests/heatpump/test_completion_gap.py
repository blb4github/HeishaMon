#!/usr/bin/env python3
"""Exercise the actual ESP32 exchange state and setting pacing on a host C++ compiler."""
from pathlib import Path
import subprocess
import tempfile

source = (Path(__file__).resolve().parents[2] / "HeishaMon/HeishaMon.ino").read_text()
declarations = source[source.index("#ifndef HEISHAMON_HP_COMMAND_GAP_MS"):source.index("static uint32_t lostCommandLogs")]
functions = source[source.index("static HeatpumpExchange currentHeatpumpExchange() {"):source.index("static void logHeatpumpCommandFromTx(char* message) {")]

harness = """
#include <cassert>
#include <cstdint>
#include <cstring>
#include <climits>
#include <cstdio>
struct cmdbuffer_t { unsigned char data[256]; };
using portMUX_TYPE = int;
#define portMUX_INITIALIZER_UNLOCKED 0
#define portENTER_CRITICAL(x) ((void)(x))
#define portEXIT_CRITICAL(x) ((void)(x))
static unsigned long clock_ms = 0;
static unsigned long millis() { return clock_ms; }
""" + declarations + functions + """
static bool allowed(unsigned long now) {
  const auto current = currentHeatpumpExchange();
  return !current.active && heatpumpSettingGapElapsed(current, now);
}

int main() {
  QueuedHeatpumpCommand setting{};
  setting.frame.data[0] = 0xf1;
  setting.id = 42;
  assert(allowed(0));
  auto generation = startHeatpumpExchange(10, &setting);
  assert(!allowed(400));
  clock_ms = 400;
  assert(finishHeatpumpExchange(generation));
  assert(!allowed(400));
  assert(!allowed(649));
  assert(allowed(650));

  // Poll traffic must not reset the setting completion timestamp.
  auto poll = startHeatpumpExchange(430, nullptr);
  clock_ms = 600;
  assert(finishHeatpumpExchange(poll));
  assert(!allowed(649));
  assert(allowed(650));

  // A stale RX/timeout generation must not finish the newer transaction.
  auto next = startHeatpumpExchange(650, &setting);
  clock_ms = 700;
  assert(!finishHeatpumpExchange(generation));
  assert(!allowed(700));
  // No valid reply: normal timeout uses the same finish function.
  clock_ms = 2651;
  assert(finishHeatpumpExchange(next));
  assert(!allowed(2900));
  assert(allowed(2901));
  clock_ms = 2800;
  assert(!finishHeatpumpExchange(next));
  assert(allowed(2901));

  // Incomplete UART write also uses finish, even in the same millisecond.
  next = startHeatpumpExchange(3000, &setting);
  clock_ms = 3000;
  assert(finishHeatpumpExchange(next));
  assert(!allowed(3249));
  assert(allowed(3250));

  // Non-setting queued commands don't update setting completion.
  QueuedHeatpumpCommand query{};
  query.frame.data[0] = 0x71;
  next = startHeatpumpExchange(3300, &query);
  clock_ms = 3400;
  assert(finishHeatpumpExchange(next));
  assert(allowed(3400));

  // Millis rollover: unsigned arithmetic must keep the full interval.
  next = startHeatpumpExchange(ULONG_MAX - 100, &setting);
  clock_ms = ULONG_MAX - 10;
  assert(finishHeatpumpExchange(next));
  assert(!allowed(238));
  assert(allowed(239));
  std::puts("PASS: completion gap, timeout, incomplete write, queries, stale generation and rollover");
}
"""
with tempfile.TemporaryDirectory() as tmp:
    cpp = Path(tmp) / "test.cpp"
    binary = Path(tmp) / "test"
    cpp.write_text(harness)
    subprocess.run(["g++", "-std=c++11", "-Wall", "-Wextra", "-Werror", str(cpp), "-o", str(binary)], check=True)
    subprocess.run([str(binary)], check=True)
