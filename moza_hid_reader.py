#!/usr/bin/env python3
"""
Simple HID reader for Moza Racing Sim devices.
Reads raw input data from the device (steering, pedals, buttons, etc.)
Displays visual bars for steering, throttle, and brake.
"""

import hid
import time
import sys
import os
import struct

# Moza Racing vendor ID (common ones)
MOZA_VENDOR_IDS = [0x346E]  # Moza Racing VID

# Bar display settings
BAR_WIDTH = 50
STEERING_BAR_WIDTH = 50


def clear_line():
    """Move cursor up and clear line."""
    sys.stdout.write('\033[F\033[K')


def draw_steering_bar(value, min_val=0, max_val=65535):
    """
    Draw a centered steering bar.
    Value at center = straight, left/right shows turn direction.
    """
    # Avoid division by zero
    if max_val == min_val:
        normalized = 0.5
    else:
        normalized = (value - min_val) / (max_val - min_val)  # 0.0 to 1.0
    
    # Clamp to valid range
    normalized = max(0.0, min(1.0, normalized))
    
    center_pos = STEERING_BAR_WIDTH // 2
    
    # Calculate position (0 = full left, center = straight, max = full right)
    pos = int(normalized * STEERING_BAR_WIDTH)
    
    bar = [' '] * STEERING_BAR_WIDTH
    bar[center_pos] = '|'  # Center marker
    
    if pos < center_pos:
        # Turning left
        for i in range(pos, center_pos):
            bar[i] = '█'
    elif pos > center_pos:
        # Turning right
        for i in range(center_pos + 1, min(pos + 1, STEERING_BAR_WIDTH)):
            bar[i] = '█'
    
    bar_str = ''.join(bar)
    percentage = (normalized - 0.5) * 200  # -100% to +100%
    direction = "LEFT " if percentage < -1 else "RIGHT" if percentage > 1 else "CENTER"
    
    return f"[{bar_str}] {percentage:+6.1f}% {direction}"


def draw_pedal_bar(value, max_val=255, label="", color_code=""):
    """Draw a horizontal progress bar for pedal input."""
    if max_val == 0:
        percentage = 0
    else:
        percentage = min(100, (value / max_val) * 100)
    
    filled = int((percentage / 100) * BAR_WIDTH)
    empty = BAR_WIDTH - filled
    
    bar = '█' * filled + '░' * empty
    return f"{label:10} [{bar}] {percentage:5.1f}%"


def list_hid_devices():
    """List all connected HID devices."""
    print("=" * 70)
    print("Available HID Devices:")
    print("=" * 70)
    
    devices = hid.enumerate()
    moza_devices = []
    
    for i, device in enumerate(devices):
        vid = device['vendor_id']
        pid = device['product_id']
        manufacturer = device.get('manufacturer_string', 'Unknown')
        product = device.get('product_string', 'Unknown')
        
        # Check if it's a Moza device
        is_moza = vid in MOZA_VENDOR_IDS or 'moza' in str(product).lower() or 'moza' in str(manufacturer).lower()
        
        if is_moza:
            moza_devices.append(device)
            marker = " <-- MOZA DEVICE"
        else:
            marker = ""
        
        print(f"\n[{i}] VID: 0x{vid:04X}, PID: 0x{pid:04X}{marker}")
        print(f"    Manufacturer: {manufacturer}")
        print(f"    Product: {product}")
    
    print("\n" + "=" * 70)
    return devices, moza_devices


def read_device(device_info):
    """Read data from a HID device and display visual bars."""
    vid = device_info['vendor_id']
    pid = device_info['product_id']
    product = device_info.get('product_string', 'Unknown')
    
    print(f"\nConnecting to: {product} (VID: 0x{vid:04X}, PID: 0x{pid:04X})")
    
    try:
        # Open device
        device = hid.device()
        device.open_path(device_info['path'])
        device.set_nonblocking(True)
        
        print("Connected! Reading data... (Press Ctrl+C to stop)")
        print("Turn your wheel LEFT and RIGHT to calibrate steering range!")
        print("Press THROTTLE and BRAKE to see which bytes change.\n")
        
        # Initial display
        print("\n" * 11)  # Reserve space for display
        
        last_data = None
        
        # Hardcoded steering range (from calibration)
        steering_min = 16777217
        steering_max = 33554177
        
        
        while True:
            data = device.read(64)
            
            if data:
                last_data = data
                
                # Parse values (adjust these based on your device!)
                # Try 32-bit steering (little-endian) - Moza may use larger values
                if len(data) >= 4:
                    steering = (data[3] << 24) | (data[2] << 16) | (data[1] << 8) | data[0]
                elif len(data) >= 2:
                    steering = (data[1] << 8) | data[0]  # 16-bit steering
                else:
                    steering = 0
                
                # Use hardcoded steering range
                display_min = steering_min
                display_max = steering_max
                
                # ============================================
                # MOZA PEDAL - Signed 16-bit (int16_t)
                # Based on official SDK: throttle/brake are int16_t
                # Idle = 0x8000 (-32768), Full = 0x7FFF (+32767)
                # Throttle: bytes 5+6, Brake: bytes 11+12
                # ============================================
                if len(data) >= 13:
                    # Read as signed 16-bit little-endian
                    throttle_signed = struct.unpack('<h', bytes([data[5], data[6]]))[0]
                    brake_signed = struct.unpack('<h', bytes([data[11], data[12]]))[0]
                    
                    # Convert from [-32768, 32767] to [0, 65535]
                    throttle = throttle_signed + 32768
                    brake = brake_signed + 32768
                else:
                    throttle = 0
                    brake = 0
                
                # Move cursor up and redraw
                sys.stdout.write('\033[11F')  # Move up 11 lines
                
                # Show first 16 bytes with their indices for debugging
                raw_display = ""
                for i in range(min(16, len(data))):
                    raw_display += f"{i:2d}:{data[i]:3d} "
                
                # Draw the display
                print("┌" + "─" * 78 + "┐")
                print(f"│  STEERING  {draw_steering_bar(steering, display_min, display_max):64} │")
                print(f"│  Raw: {steering:12d}                                                            │")
                print("│" + " " * 78 + "│")
                print(f"│  {draw_pedal_bar(throttle, 65535, 'THROTTLE'):74} │")
                print(f"│  {draw_pedal_bar(brake, 65535, 'BRAKE'):74} │")
                print("│" + " " * 78 + "│")
                print(f"│  Raw bytes (index:value):                                                    │")
                print(f"│  {raw_display:76} │")
                print(f"│  Throttle={throttle:5d}/65535   Brake={brake:5d}/65535                                   │")
                print("└" + "─" * 78 + "┘")
                
                sys.stdout.flush()
            
            time.sleep(0.016)  # ~60fps update rate
            
    except KeyboardInterrupt:
        print("\n\nStopped by user.")
        if last_data:
            print(f"Last raw data ({len(last_data)} bytes):")
            print(f"  {' '.join(f'{b:02X}' for b in last_data)}")
            print(f"\nCalibrated steering range: {steering_min} to {steering_max}")
    except Exception as e:
        print(f"\nError: {e}")
    finally:
        device.close()
        print("Device closed.")


def main():
    print("\n🏎️  Moza Racing Sim HID Reader")
    print("=" * 70)
    
    # List all devices
    all_devices, moza_devices = list_hid_devices()
    
    if not all_devices:
        print("No HID devices found!")
        sys.exit(1)
    
    # Auto-select first Moza device if found
    if moza_devices:
        print(f"\nFound {len(moza_devices)} Moza device(s)!")
        print("Auto-selecting first Moza device...")
        read_device(moza_devices[0])
    else:
        # Fall back to manual selection if no Moza device found
        print("\nNo Moza devices auto-detected.")
        print("Select your device manually from the list above.")
        print("\nEnter device number to read from (or 'q' to quit): ", end="")
        
        try:
            choice = input().strip()
            if choice.lower() == 'q':
                print("Goodbye!")
                sys.exit(0)
            
            device_index = int(choice)
            if 0 <= device_index < len(all_devices):
                read_device(all_devices[device_index])
            else:
                print(f"Invalid selection. Please enter 0-{len(all_devices)-1}")
        except ValueError:
            print("Invalid input. Please enter a number.")
        except KeyboardInterrupt:
            print("\nGoodbye!")


if __name__ == "__main__":
    main()
