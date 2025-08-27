#!/usr/bin/env python3
"""
Test script for Qwen Image Edit API
"""

import requests
import sys
import os
from pathlib import Path

# API endpoint
BASE_URL = "http://localhost:8000"

def test_health_check():
    """Test the health check endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/")
        print("✓ Health check successful")
        print(f"  Response: {response.json()}")
        return True
    except Exception as e:
        print(f"✗ Health check failed: {e}")
        return False

def test_edit_image(image_path: str, prompt: str, steps: int = 10):
    """Test the image editing endpoint"""
    
    if not os.path.exists(image_path):
        print(f"✗ Image file not found: {image_path}")
        return False
    
    try:
        with open(image_path, 'rb') as f:
            files = {'file': (Path(image_path).name, f, 'image/jpeg')}
            data = {
                'prompt': prompt,
                'steps': steps
            }
            
            print(f"\n📤 Sending request:")
            print(f"  Image: {image_path}")
            print(f"  Prompt: {prompt}")
            print(f"  Steps: {steps}")
            
            response = requests.post(
                f"{BASE_URL}/edit-image/",
                files=files,
                data=data
            )
            
            if response.status_code == 200:
                # Save the output image
                output_path = f"output_edited_{Path(image_path).stem}.jpg"
                with open(output_path, 'wb') as out:
                    out.write(response.content)
                
                print(f"✓ Image edited successfully")
                print(f"  Output saved to: {output_path}")
                print(f"  Edit prompt: {response.headers.get('X-Edit-Prompt', 'N/A')}")
                print(f"  Edit steps: {response.headers.get('X-Edit-Steps', 'N/A')}")
                return True
            else:
                print(f"✗ Edit failed with status {response.status_code}")
                print(f"  Error: {response.text}")
                return False
                
    except Exception as e:
        print(f"✗ Request failed: {e}")
        return False

def create_test_image():
    """Create a simple test image if none exists"""
    from PIL import Image, ImageDraw, ImageFont
    
    test_image_path = "test_image.jpg"
    
    if not os.path.exists(test_image_path):
        print("Creating test image...")
        
        # Create a simple test image
        img = Image.new('RGB', (512, 512), color='white')
        draw = ImageDraw.Draw(img)
        
        # Draw some shapes
        draw.rectangle([50, 50, 200, 200], fill='blue', outline='black', width=3)
        draw.ellipse([250, 50, 400, 200], fill='red', outline='black', width=3)
        draw.polygon([(100, 300), (200, 450), (50, 450)], fill='green', outline='black', width=3)
        
        # Add text
        try:
            # Try to use a better font if available
            from PIL import ImageFont
            font = ImageFont.load_default()
            draw.text((150, 250), "Test Image", fill='black', font=font)
        except:
            draw.text((150, 250), "Test Image", fill='black')
        
        img.save(test_image_path, 'JPEG', quality=95)
        print(f"✓ Test image created: {test_image_path}")
    
    return test_image_path

def main():
    """Main test function"""
    print("=" * 50)
    print("Qwen Image Edit API Test Suite")
    print("=" * 50)
    
    # Test 1: Health check
    print("\n1. Testing health check...")
    if not test_health_check():
        print("\n⚠️  Server might not be running. Start it with:")
        print("  python main.py")
        print("  or")
        print("  uvicorn main:app --host 0.0.0.0 --port 8000")
        sys.exit(1)
    
    # Test 2: Create or use test image
    print("\n2. Preparing test image...")
    test_image = create_test_image()
    
    # Test 3: Edit image with different prompts
    print("\n3. Testing image editing...")
    
    test_cases = [
        {
            "prompt": "Add a sunset sky background",
            "steps": 10
        },
        {
            "prompt": "Make it look like a painting",
            "steps": 15
        },
        {
            "prompt": "Add some clouds and make it more colorful",
            "steps": 20
        }
    ]
    
    for i, test in enumerate(test_cases, 1):
        print(f"\n  Test {i}/{len(test_cases)}:")
        success = test_edit_image(
            test_image,
            test["prompt"],
            test["steps"]
        )
        
        if not success:
            print("  ⚠️  This test failed, but continuing...")
    
    print("\n" + "=" * 50)
    print("✅ Test suite completed!")
    print("=" * 50)

if __name__ == "__main__":
    main()