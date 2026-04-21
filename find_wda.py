import inspect
from pymobiledevice3.services.dvt.testmanaged.xcuitest import XCUITestService, TestConfig

# Check TestConfig structure
print("TestConfig fields:")
if hasattr(TestConfig, '__dataclass_fields__'):
    for name, field in TestConfig.__dataclass_fields__.items():
        print(f"  {name}: {field.type} = {field.default if field.default is not field.default_factory else '...'}")
else:
    print(inspect.signature(TestConfig.__init__))

# Check if there's a simpler way
try:
    src = inspect.getsource(TestConfig)
    print(f"\n=== TestConfig source ===")
    print(src[:2000])
except Exception as e:
    print(f"Cannot get source: {e}")
