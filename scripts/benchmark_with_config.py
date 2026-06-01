import argparse
import concurrent.futures
import json
import statistics
import time
import urllib.error
import urllib.request

SLEEP_BETWEEN_POLLS = 0.05
MAX_WAIT = 30.0


def http_json(method, url, body=None, timeout=10):
    data = None if body is None else json.dumps(body).encode("utf-8")
    req = urllib.request.Request(url, data=data, method=method)
    if body is not None:
        req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode())


def one_order(base_url, order_payload):
    root = base_url.rstrip("/")
    t0 = time.perf_counter()

    created = http_json("POST", f"{root}/orders", order_payload)
    order_id = created["order_id"]

    while time.perf_counter() - t0 < MAX_WAIT:
        try:
            order = http_json("GET", f"{root}/orders/{order_id}")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                time.sleep(SLEEP_BETWEEN_POLLS)
                continue
            raise

        status = order.get("status", "")
        if status in ("CONFIRMED", "FAILED"):
            reason = order.get("reason")
            return (time.perf_counter() - t0) * 1000, order_id, status, reason

        time.sleep(SLEEP_BETWEEN_POLLS)

    raise TimeoutError(order_id)


def main():
    parser = argparse.ArgumentParser(description="Benchmark order flow via Nginx")
    parser.add_argument("--base-url", default="http://127.0.0.1:8000")
    parser.add_argument("--runs", type=int, default=200)
    parser.add_argument("--concurrency", type=int, default=10)
    parser.add_argument("--sku", default="tshirt-white-m")
    parser.add_argument("--unit-price", type=float, default=9.99)
    parser.add_argument("--qty", type=int, default=1)
    parser.add_argument(
        "--out",
        default="",
        help="Optional path to save full console output",
    )
    args = parser.parse_args()

    order = {
        "customer_id": "benchmark",
        "items": [{"sku": args.sku, "qty": args.qty, "unit_price": args.unit_price}],
    }

    lines = []

    def log(msg=""):
        lines.append(msg)
        print(msg)

    wall_start = time.perf_counter()
    log(f"POST {args.base_url}/orders  sku={args.sku} qty={args.qty} unit_price={args.unit_price}")
    log(f"runs={args.runs} concurrency={args.concurrency}")
    log()

    times_ms = []
    failures = 0
    confirmed = 0
    failed_status = 0

    with concurrent.futures.ThreadPoolExecutor(max_workers=args.concurrency) as executor:
        futures = [executor.submit(one_order, args.base_url, order) for _ in range(args.runs)]
        for i, future in enumerate(concurrent.futures.as_completed(futures), start=1):
            try:
                ms, order_id, status, reason = future.result()
                times_ms.append(ms)
                if status == "CONFIRMED":
                    confirmed += 1
                else:
                    failed_status += 1
                extra = f"  ({reason})" if reason else ""
                log(f"{i:4}  {ms:7.1f} ms  {status}{extra}")
            except Exception as e:
                failures += 1
                log(f"{i:4}  ERROR  {e}")

    wall = time.perf_counter() - wall_start

    if not times_ms:
        log("No results.")
        if args.out:
            with open(args.out, "w", encoding="utf-8") as f:
                f.write("\n".join(lines) + "\n")
        return

    times_ms.sort()
    n = len(times_ms)
    p95 = times_ms[int(0.95 * (n - 1))]

    log()
    log("Summary (milliseconds, POST -> terminal GET)")
    log(f"  count          {n}")
    log(f"  failed         {failures}")
    log(f"  confirmed      {confirmed}")
    log(f"  failed_status  {failed_status}")
    log(f"  min            {times_ms[0]:.1f}")
    log(f"  max            {times_ms[-1]:.1f}")
    log(f"  mean           {statistics.mean(times_ms):.1f}")
    if n > 1:
        log(f"  stdev          {statistics.stdev(times_ms):.1f}")
    log(f"  median         {statistics.median(times_ms):.1f}")
    log(f"  p95            {p95:.1f}")
    log(f"  WALL_SECONDS   {wall:.4f}")
    log(f"  THROUGHPUT     {n / wall:.2f}")

    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        print(f"Wrote {args.out}")


if __name__ == "__main__":
    main()
