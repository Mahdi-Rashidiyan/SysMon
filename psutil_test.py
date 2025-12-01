import psutil

print('===psutil diagnostic====\n')

print("1. CPU Count (logical=False):")
try:
    physical = psutil.cpu_count(logical=False)
    print(f"   Result: {physical}")
    print(f"   Type: {type(physical)}")
except Exception as e:
    print(f"   Error: {e}")


print("\n2.  CPU Count (logical=True)")
try:
    logical = psutil.cpu_count(logical=True)
    print(f"   Result: {logical}")
    print(f"   Type: {type(logical)}")
except Exception as e:
    print(f"   Error: {e}")

print("\n3. CPU Frequency:")
try:
    freq = psutil.cpu_freq()
    print(f"  Result: {freq}")
    if freq:
        print(f" Current: {freq.current}")
        print(f" Min: {freq.min}")
        print(f" Max: {freq.max}")
    else:
        print("CPU frequency not available")
except Exception as e:
    print(f" Error: {e}")

print("\n4. CPU Percent (per core)")
try:
    percent = psutil.cpu_percent(interval=1, percpu=True)
    print(f"  Result: {percent}")
    print(f"  Length: {len(percent)}")
except Exception as e:
    print(f"  Error: {e}")

print("\n5. Virtual Memory:")
try:
    mem = psutil.virtual_memory()
    print(f" Total: {mem.total}")
    print(f" Available: {mem.available}")
    print(f" Percent: {mem.percent}")
except Exception as e:
    print(f"  Error: {e}")


print("\n=== End Diagnostic ====")