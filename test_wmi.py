import wmi
import sys

def test_wmi():
    w = wmi.WMI()
    print("--- Win32_Battery ---")
    for b in w.Win32_Battery():
        try:
            print("Name:", b.Name)
            print("DesignCapacity:", b.DesignCapacity)
            print("FullChargeCapacity:", b.FullChargeCapacity)
            print("BatteryStatus:", b.BatteryStatus)
        except Exception:
            pass
    print("--- root\\wmi ---")
    try:
        w2 = wmi.WMI(namespace="root\\wmi")
        for b in w2.BatteryFullChargedCapacity():
            print("FullChargedCapacity:", b.FullChargedCapacity)
        for b in w2.BatteryStaticData():
            print("DesignedCapacity:", b.DesignedCapacity)
            print("DeviceName:", b.DeviceName)
            print("ManufactureName:", b.ManufactureName)
            print("Chemistry:", b.Chemistry)
        for b in w2.BatteryCycleCount():
            print("CycleCount:", b.CycleCount)
    except Exception as e:
        print("Error accessing root\\wmi:", e)

if __name__ == "__main__":
    test_wmi()
