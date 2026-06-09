import wmi
import sys

def test_extended_wmi():
    print("--- Testing Extended WMI Battery Stats ---")
    try:
        import pythoncom
        pythoncom.CoInitialize()
        w2 = wmi.WMI(namespace="root\\wmi")
        
        print("1. BatteryStaticData:")
        for b in w2.BatteryStaticData():
            print(f"  ManufactureDate: {getattr(b, 'ManufactureDate', 'N/A')}")
            print(f"  ManufactureName: {getattr(b, 'ManufactureName', 'N/A')}")
            print(f"  Chemistry: {getattr(b, 'Chemistry', 'N/A')}")
            print(f"  DesignedCapacity: {getattr(b, 'DesignedCapacity', 'N/A')}")

        print("\n2. BatteryFullChargedCapacity:")
        for b in w2.BatteryFullChargedCapacity():
            print(f"  FullChargedCapacity: {getattr(b, 'FullChargedCapacity', 'N/A')}")
            
        print("\n3. BatteryStatus:")
        for b in w2.BatteryStatus():
            print(f"  ChargeRate: {getattr(b, 'ChargeRate', 'N/A')}")
            print(f"  DischargeRate: {getattr(b, 'DischargeRate', 'N/A')}")
            print(f"  Voltage: {getattr(b, 'Voltage', 'N/A')}")

        print("\n4. BatteryTemperature:")
        try:
            for b in w2.BatteryTemperature():
                print(f"  Temperature: {getattr(b, 'Temperature', 'N/A')}")
        except Exception as e:
            print(f"  Temperature not supported: {e}")
            
    except Exception as e:
        print("Error:", e)

if __name__ == "__main__":
    test_extended_wmi()
