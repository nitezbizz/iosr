"""
Start WebDriverAgent on iOS device via XCUITest using pymobiledevice3.
Uses tunneld for iOS 17+ compatibility.

Usage: 
  1. First ensure tunneld is running (admin): python -m pymobiledevice3 remote tunneld
  2. Then run: python start_wda.py
  3. Then in another terminal: python app.py
"""
import asyncio
import json
import sys
import urllib.request

WDA_BUNDLE_ID = "com.facebook.WebDriverAgentRunner.xctrunner.587CS8TTRT"


def get_tunnel_info():
    """Get the tunnel address from tunneld."""
    try:
        resp = urllib.request.urlopen("http://127.0.0.1:49151", timeout=5)
        data = json.loads(resp.read().decode())
        for udid, tunnels in data.items():
            if tunnels:
                return udid, tunnels[0]["tunnel-address"], tunnels[0]["tunnel-port"]
    except Exception as e:
        print(f"ERROR: Cannot connect to tunneld: {e}")
        print("Make sure tunneld is running as admin:")
        print("  Start-Process powershell -Verb RunAs -ArgumentList '-NoExit', '-Command', 'python -m pymobiledevice3 remote tunneld'")
        sys.exit(1)
    return None, None, None


async def main():
    print("=" * 55)
    print("  WebDriverAgent XCUITest Launcher")
    print("  (pymobiledevice3 + tunneld)")
    print("=" * 55)

    # Get tunnel info
    print("\n[1] Getting tunnel info...")
    udid, tunnel_addr, tunnel_port = get_tunnel_info()
    print(f"    UDID: {udid}")
    print(f"    Tunnel: {tunnel_addr}:{tunnel_port}")

    # Connect via RSD (tunnel)
    print("\n[2] Connecting via RSD tunnel...")
    from pymobiledevice3.remote.remote_service_discovery import RemoteServiceDiscoveryService

    rsd = RemoteServiceDiscoveryService((tunnel_addr, tunnel_port))
    await rsd.connect()
    print(f"    Connected to device via tunnel")

    # Create test config
    print(f"\n[3] Creating test config for WDA...")
    print(f"    Bundle ID: {WDA_BUNDLE_ID}")
    from pymobiledevice3.services.dvt.testmanaged.xcuitest import XCUITestService, TestConfig

    cfg = await TestConfig.create_for(rsd, WDA_BUNDLE_ID)
    print(f"    Runner: {cfg.runner_app_info.get('CFBundleExecutable', '?')}")

    # Set WDA env
    cfg.runner_app_env = {
        "USE_PORT": "8100",
        "MJPEG_SERVER_PORT": "9100",
    }

    # Start XCUITest
    print(f"\n[4] Starting WDA via XCUITest...")
    print(f"    WDA will listen on device port 8100")
    print(f"\n    Once started, run in another terminal:")
    print(f"    python -m tidevice relay 8100 8100")
    print(f"    python app.py")
    print(f"\n    Press Ctrl+C to stop WDA.\n")

    service = XCUITestService(rsd)
    try:
        await service.run(cfg)
    except Exception as e:
        print(f"\nWDA error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        rsd.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nDone.")
