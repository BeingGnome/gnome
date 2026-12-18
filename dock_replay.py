"""Garden dock | Offline evidence checker. Run python3 dock_replay.py [observations.csv]
No hardware access, motor commands or power switching. Illustrative timing only.
CSV header: second,left,right,dry,temp_ok,external_power,battery_ma
Use whole seconds starting at 0. Flags are 1/0. Blank means unknown.
left/right = independent seating switches. Positive mA flows INTO the pack,
never substitute adapter current or driver load. Use simulated data until
sensor provenance, sign, uncertainty and limits have been validated.
"""
import csv, math, sys

class Observer:
    def __init__(self):
        self.last = -1
        self.seated = self.gain = 0
        self.fault = None

    def step(self, second, left, right, dry, temp_ok, external_power, battery_ma):
        if self.fault:
            return self.fault
        def stop(reason):
            self.fault = "STOP / " + reason
            return self.fault
        if second != self.last + 1:
            return stop("missing or out-of-order sample")
        self.last = second
        if any(x not in (0,1) for x in (left,right,dry,temp_ok,external_power)):
            return stop("unknown flag")
        if not dry or not temp_ok:
            return stop("environment")
        if not (left and right):
            if external_power or self.seated >= 3:
                return stop("unexpected power or lost seating")
            self.seated = 0
            return "ALIGN" if left == right else "PARTIAL"
        self.seated += 1
        if self.seated < 3:
            return stop("early power") if external_power else "SETTLING"
        if not external_power:
            if self.gain:
                return stop("power lost")
            return "PARKED"
        if battery_ma is None or not math.isfinite(battery_ma):
            return stop("battery current unknown")
        if battery_ma <= 100:
            return stop("net charge unproven; check full state separately")
        self.gain += 1
        return "NET CHARGE OBSERVED" if self.gain >= 5 else "VERIFYING"

def replay(rows):
    observer = Observer()
    for row in rows:
        yield observer.step(*row)

def tests():
    parked = (1,1,1,1,0,None)
    power = (1,1,1,1,1,250)
    def run(seq):
        return list(replay((i,*r) for i,r in enumerate(seq)))[-1]
    p = [parked]*3
    good = p+[power]*5
    cases = [
        (p,"PARKED"), (good,"NET CHARGE OBSERVED"), (good[:-1],"VERIFYING"),
        ([power],"STOP"), ([(1,0,1,1,0,None)],"PARTIAL"),
        (good+[parked],"STOP"), (good+[(0,1,1,1,1,250)],"STOP"),
        ([(1,1,0,1,0,None)]+good,"STOP"), (p+[(1,1,1,0,1,250)],"STOP"),
        (p+[(1,1,None,1,1,250)],"STOP")]
    cases += [(p+[(*power[:-1],v)],"STOP") for v in (None,0,-200,100,float("nan"))]
    for seq, expected in cases:
        if not run(seq).startswith(expected):
            raise RuntimeError((seq,expected))
    if not Observer().step(2,*parked).startswith("STOP"):
        raise RuntimeError("timeline")
    print(len(cases)+1,"synthetic checks passed")
    for i,state in enumerate(replay((i,*r) for i,r in enumerate(good))):
        print(i,state)

def read(file):
    rows = csv.reader(file)
    if next(rows,None) != "second,left,right,dry,temp_ok,external_power,battery_ma".split(","):
        raise ValueError("Expected the header in the module instructions")
    for row in rows:
        if len(row)!=7:
            raise ValueError("Expected seven columns")
        yield [int(v) if v else None for v in row[:-1]]+[float(row[-1]) if row[-1] else None]

if __name__ == "__main__":
    if len(sys.argv)==1:
        tests()
    else:
        with open(sys.argv[1],newline="") as file:
            for i,state in enumerate(replay(read(file))):
                print(i,state)
