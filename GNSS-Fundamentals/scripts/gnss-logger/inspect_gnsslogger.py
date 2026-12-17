"""GNSSLogger TXT 文件清点与第一条可用 GPS L1 记录的复算。只需 Python 3.8+。
用法：python inspect_gnsslogger.py [gnss_log.txt]
仅演示 GPS L1 完整周内时，不能代替多星座 RINEX 转换或质量控制。
"""
import csv
import sys
from pathlib import Path
from decimal import Decimal as D, getcontext
from collections import Counter, defaultdict

getcontext().prec = 40
C, NS, WEEK = D(299792458), D(10)**9, 604800 * 10**9
RAW_KEYS = ("TimeNanos", "FullBiasNanos", "BiasNanos", "TimeOffsetNanos",
            "ReceivedSvTimeNanos", "State", "Svid", "ConstellationType",
            "CarrierFrequencyHz")

def number(r, name):
    x = D(r[name])
    if not x.is_finite():
        raise ValueError(name)
    return x

def integer(r, name):
    x = number(r, name)
    if x != x.to_integral_value():
        raise ValueError(name)
    return int(x)

def delta_ns(tow, tx):
    diff = tow - tx
    if diff < -WEEK // 2:
        diff += WEEK
    elif diff > WEEK // 2:
        diff -= WEEK
    return diff

def gps_l1(r):
    """只接受已知/已解周内时间、无码毫秒模糊度的 GPS L1。缺偏差时严格跳过。"""
    if any(not r.get(k) for k in RAW_KEYS) or integer(r, "ConstellationType") != 1:
        return None
    hz = number(r, "CarrierFrequencyHz")
    if abs(hz - 1575420000) > 10000:  # 教学识别窗，不是质量阈值
        return None
    state = integer(r, "State")
    if not state & (8 | 16384) or state & 16:
        return None
    base = integer(r, "TimeNanos") - integer(r, "FullBiasNanos")
    rx = D(base) + number(r, "TimeOffsetNanos") - number(r, "BiasNanos")
    tx = integer(r, "ReceivedSvTimeNanos")
    if rx <= 0 or not 0 <= tx < WEEK:
        return None
    week, tow = divmod(rx, WEEK)
    dt = delta_ns(tow,tx)
    if not 0 < dt < NS:  # 仅拦截明显的时间错误
        return None
    ans = {"satellite": "G%02d" % integer(r,"Svid"), "CodeType":r.get("CodeType") or "unknown",
           "State":state, "week":int(week), "rx_tow_ns":tow,"tx_tow_ns":tx,
           "dt_ns":dt, "raw_P_m":C*dt/NS}
    if r.get("ReceivedSvTimeUncertaintyNanos"):
        ans["sigma_P_tx_m"] = C*number(r,"ReceivedSvTimeUncertaintyNanos")/NS
    adr_state = integer(r,"AccumulatedDeltaRangeState") if r.get("AccumulatedDeltaRangeState") else None
    ans["ADRState"] = adr_state
    if adr_state is not None:
        ans["reset_or_slip"] = bool(adr_state & 6)
        ans["half_cycle"] = ("unknown" if not adr_state & 16 else
                             "resolved" if adr_state & 8 else "unresolved")
    for label, f in [("reported",hz),("nominal",D(1575420000))]:
        wl = C/f
        ans[label+"_lambda_m"]=wl
        if adr_state is not None and adr_state & 1 and r.get("AccumulatedDeltaRangeMeters"):
            ans[label+"_L_cycles"]=number(r,"AccumulatedDeltaRangeMeters")/wl
            if r.get("AccumulatedDeltaRangeUncertaintyMeters"):
                ans[label+"_sigma_L_cycles"]=number(r,"AccumulatedDeltaRangeUncertaintyMeters")/wl
        if r.get("PseudorangeRateMetersPerSecond"):
            ans[label+"_D_Hz"]=-number(r,"PseudorangeRateMetersPerSecond")/wl
            if r.get("PseudorangeRateUncertaintyMetersPerSecond"):
                ans[label+"_sigma_D_Hz"]=number(r,"PseudorangeRateUncertaintyMetersPerSecond")/wl
    if r.get("Cn0DbHz"):
        ans["S_dBHz"]=number(r,"Cn0DbHz")
    return ans

def inspect(path):
    counts, warnings, nonempty = Counter(), Counter(), Counter()
    headers, fields = {}, defaultdict(list)
    first = None
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line_number, line in enumerate(stream,1):
            s=line.strip()
            if not s:
                continue
            header=s.startswith("#")
            if header:s=s[1:].strip()
            if not s:continue
            row=[x.strip() for x in next(csv.reader([s]))]
            tag=row[0]
            if header:
                if len(row)>1 and tag.isidentifier():
                    headers[tag]=row[1:]
                    for k in row[1:]:
                        if k not in fields[tag]:fields[tag].append(k)
                continue
            if tag.startswith(("$","!")):tag="NMEA"
            counts[tag]+=1
            if tag!="Raw":continue
            if tag not in headers:
                warnings["Raw missing header"]+=1
                continue
            keys=headers[tag]
            if len(row)-1 != len(keys):
                warnings["Raw width mismatch"]+=1
                continue
            r=dict(zip(keys,row[1:]))
            nonempty.update(k for k,v in r.items() if v)
            if first is None:
                try:
                    candidate=gps_l1(r)
                except (ValueError,ArithmeticError,KeyError):
                    warnings["invalid numeric field during sample search"]+=1
                    continue
                if candidate is not None:first=(line_number,candidate)
    print("Records (counts of lines, not epochs):",dict(counts))
    print("Parsing warnings:",dict(warnings))
    if counts["Raw"]:
        print("Nonempty fields among width-matched Raw lines:")
        for k in fields["Raw"]:print(f"  {k}: {nonempty[k]}")
    if first is None:
        print("No GPS L1 row met the example requirements.")
        return None
    print("First eligible GPS L1 record at line", first[0])
    for k,x in first[1].items():
        print(k,format(x,".12f") if isinstance(x,D) else x)
    return first[1]

if __name__=="__main__":
    if len(sys.argv) > 1:
        path = Path(sys.argv[1])
    else:
        script = Path(__file__).resolve()
        path = script.with_name("G01-example.txt")
        if not path.is_file() and len(script.parents) >= 3:
            path = script.parents[2] / "data" / "gnss-logger" / "G01-example.txt"
    result = inspect(path)
    if len(sys.argv)==1:
        assert result["week"]==2186 and result["dt_ns"]==72412077
        assert abs(result["raw_P_m"]-D("21708594.552715266")) < D("1e-8")
        assert result["half_cycle"]=="unresolved" and result["reported_D_Hz"]>0
        assert delta_ns(20000000,WEEK-50000000)==70000000
        print("Example checks passed.")
