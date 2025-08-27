from fastapi import FastAPI, UploadFile, File, Form, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import tempfile
import subprocess
import os
import sys
import platform
import shutil
from typing import Optional, List
from PIL import Image
import io
import asyncio
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

app = FastAPI(
    title="Qwen Image Edit API for Mac Silicon", 
    version="2.0.0",
    description="Local API for Qwen-Image-Edit optimized for Apple Silicon (M1/M2/M3/M4)"
)

# Add CORS middleware for web clients
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Thread pool for CPU-intensive tasks
executor = ThreadPoolExecutor(max_workers=4)

def get_system_info():
    """Get system information for Mac Silicon detection"""
    info = {
        "platform": platform.system(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "python_version": sys.version,
        "is_mac_silicon": False,
        "silicon_type": None
    }
    
    if info["platform"] == "Darwin" and info["machine"] == "arm64":
        info["is_mac_silicon"] = True
        # Try to detect specific chip
        try:
            result = subprocess.run(
                ["sysctl", "-n", "machdep.cpu.brand_string"],
                capture_output=True,
                text=True
            )
            brand = result.stdout.strip()
            if "M1" in brand:
                info["silicon_type"] = "M1"
            elif "M2" in brand:
                info["silicon_type"] = "M2"
            elif "M3" in brand:
                info["silicon_type"] = "M3"
            elif "M4" in brand:
                info["silicon_type"] = "M4"
            else:
                info["silicon_type"] = "Unknown Apple Silicon"
        except:
            info["silicon_type"] = "Apple Silicon"
    
    return info

def check_qwen_installation():
    """Check multiple ways to run Qwen-Image-Edit"""
    methods = {
        "cli": False,
        "python_module": False,
        "uvx": False
    }
    
    # Check CLI installation
    try:
        result = subprocess.run(
            ["which", "qwen-image-mps"], 
            capture_output=True, 
            text=True
        )
        methods["cli"] = result.returncode == 0
    except:
        pass
    
    # Check Python module
    try:
        import qwen_image_mps
        methods["python_module"] = True
    except ImportError:
        pass
    
    # Check uvx availability
    try:
        result = subprocess.run(
            ["which", "uvx"], 
            capture_output=True, 
            text=True
        )
        methods["uvx"] = result.returncode == 0
    except:
        pass
    
    return methods

def optimize_for_silicon(system_info):
    """Get optimization settings based on Mac Silicon type"""
    settings = {
        "max_batch_size": 5,
        "default_steps": 10,
        "max_steps": 50,
        "use_mps": True,
        "memory_fraction": 0.7
    }
    
    if system_info["silicon_type"] == "M1":
        settings["max_batch_size"] = 3
        settings["memory_fraction"] = 0.6
    elif system_info["silicon_type"] == "M2":
        settings["max_batch_size"] = 4
        settings["memory_fraction"] = 0.65
    elif system_info["silicon_type"] == "M3":
        settings["max_batch_size"] = 5
        settings["memory_fraction"] = 0.7
    elif system_info["silicon_type"] == "M4":
        settings["max_batch_size"] = 6
        settings["memory_fraction"] = 0.75
    
    return settings

# Get system info on startup
SYSTEM_INFO = get_system_info()
OPTIMIZATION_SETTINGS = optimize_for_silicon(SYSTEM_INFO)

@app.get("/")
async def root():
    """Health check and system info endpoint"""
    qwen_methods = check_qwen_installation()
    
    return {
        "status": "running",
        "service": "Qwen Image Edit API",
        "version": "2.0.0",
        "system": SYSTEM_INFO,
        "qwen_available": any(qwen_methods.values()),
        "qwen_methods": qwen_methods,
        "optimization_settings": OPTIMIZATION_SETTINGS,
        "endpoints": {
            "edit_image": "/edit-image/",
            "batch_edit": "/edit-images-batch/",
            "system_info": "/system-info",
            "docs": "/docs",
            "redoc": "/redoc"
        }
    }

@app.get("/system-info")
async def system_info():
    """Detailed system information for debugging"""
    import psutil
    
    memory = psutil.virtual_memory()
    
    return {
        "system": SYSTEM_INFO,
        "optimization": OPTIMIZATION_SETTINGS,
        "memory": {
            "total_gb": round(memory.total / (1024**3), 2),
            "available_gb": round(memory.available / (1024**3), 2),
            "percent_used": memory.percent
        },
        "cpu_count": psutil.cpu_count(),
        "qwen_methods": check_qwen_installation()
    }

async def process_image_with_qwen(
    input_path: str,
    output_path: str,
    prompt: str,
    steps: int
) -> bool:
    """Process image using available Qwen method"""
    qwen_methods = check_qwen_installation()
    
    # Try Python module first (most reliable)
    if qwen_methods["python_module"]:
        try:
            from qwen_image_mps import edit_image as qwen_edit
            
            # Set MPS optimization if available
            if SYSTEM_INFO["is_mac_silicon"]:
                os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] = "1"
            
            result = await asyncio.get_event_loop().run_in_executor(
                executor,
                qwen_edit,
                input_path,
                prompt,
                steps,
                output_path
            )
            
            return os.path.exists(output_path)
        except Exception as e:
            print(f"Python module method failed: {e}")
    
    # Try CLI method
    if qwen_methods["cli"]:
        try:
            cmd = [
                "qwen-image-mps", "edit",
                "-i", input_path,
                "-p", prompt,
                "-s", str(steps),
                "-o", output_path
            ]
            
            result = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await result.communicate()
            
            if result.returncode == 0 and os.path.exists(output_path):
                return True
        except Exception as e:
            print(f"CLI method failed: {e}")
    
    # Try uvx method
    if qwen_methods["uvx"]:
        try:
            cmd = [
                "uvx", "qwen-image-mps", "edit",
                "-i", input_path,
                "-p", prompt,
                "-s", str(steps),
                "-o", output_path
            ]
            
            result = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await result.communicate()
            
            if result.returncode == 0 and os.path.exists(output_path):
                return True
        except Exception as e:
            print(f"UVX method failed: {e}")
    
    return False

@app.post("/edit-image/")
async def edit_image(
    background_tasks: BackgroundTasks,
    prompt: str = Form(..., description="Text prompt for image editing"),
    steps: int = Form(None, description="Number of refinement steps"),
    file: UploadFile = File(..., description="Input image file")
):
    """
    Edit an image using Qwen-Image-Edit model optimized for Mac Silicon
    
    Args:
        prompt: Text description of desired edits
        steps: Number of refinement steps (auto-optimized if not specified)
        file: Input image to edit
    
    Returns:
        Edited image file
    """
    
    # Auto-optimize steps if not provided
    if steps is None:
        steps = OPTIMIZATION_SETTINGS["default_steps"]
    
    # Validate steps parameter
    if not 1 <= steps <= OPTIMIZATION_SETTINGS["max_steps"]:
        raise HTTPException(
            status_code=400, 
            detail=f"Steps must be between 1 and {OPTIMIZATION_SETTINGS['max_steps']}"
        )
    
    # Validate file type
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    # Check if Qwen is available
    qwen_methods = check_qwen_installation()
    if not any(qwen_methods.values()):
        raise HTTPException(
            status_code=503,
            detail="Qwen-Image-Edit is not installed. Please install using: pip install qwen-image-mps"
        )
    
    # Create temporary directory for processing
    temp_dir = tempfile.mkdtemp()
    
    try:
        # Save uploaded image
        input_path = os.path.join(temp_dir, "input.jpg")
        output_path = os.path.join(temp_dir, "output.jpg")
        
        # Read and save the uploaded file
        content = await file.read()
        
        # Convert to JPEG if needed using Pillow
        img = Image.open(io.BytesIO(content))
        
        # Handle different image modes
        if img.mode in ('RGBA', 'LA', 'P'):
            # Convert RGBA/LA/P to RGB
            rgb_img = Image.new('RGB', img.size, (255, 255, 255))
            if img.mode == 'P':
                img = img.convert('RGBA')
            rgb_img.paste(img, mask=img.split()[-1] if img.mode in ('RGBA', 'LA') else None)
            img = rgb_img
        elif img.mode not in ('RGB', 'L'):
            img = img.convert('RGB')
        
        img.save(input_path, 'JPEG', quality=95)
        
        # Process with Qwen
        success = await process_image_with_qwen(
            input_path,
            output_path,
            prompt,
            steps
        )
        
        if not success:
            raise HTTPException(
                status_code=500,
                detail="Failed to process image with Qwen-Image-Edit"
            )
        
        # Schedule cleanup in background
        background_tasks.add_task(
            lambda: shutil.rmtree(temp_dir, ignore_errors=True)
        )
        
        # Return the edited image
        return FileResponse(
            output_path,
            media_type="image/jpeg",
            filename=f"edited_{file.filename}",
            headers={
                "Cache-Control": "no-cache",
                "X-Edit-Prompt": prompt,
                "X-Edit-Steps": str(steps),
                "X-Silicon-Type": SYSTEM_INFO.get("silicon_type", "Unknown")
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        # Cleanup on error
        shutil.rmtree(temp_dir, ignore_errors=True)
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/edit-images-batch/")
async def edit_images_batch(
    background_tasks: BackgroundTasks,
    prompt: str = Form(...),
    steps: int = Form(None),
    files: List[UploadFile] = File(...)
):
    """
    Edit multiple images with the same prompt (optimized for Mac Silicon)
    
    Automatically limits batch size based on detected chip.
    """
    
    max_batch = OPTIMIZATION_SETTINGS["max_batch_size"]
    
    if len(files) > max_batch:
        raise HTTPException(
            status_code=400,
            detail=f"Maximum {max_batch} images per batch for {SYSTEM_INFO.get('silicon_type', 'your system')}"
        )
    
    results = []
    errors = []
    
    # Process images concurrently but with controlled parallelism
    tasks = []
    for i, file in enumerate(files):
        tasks.append(
            edit_image(
                background_tasks=background_tasks,
                prompt=prompt,
                steps=steps or OPTIMIZATION_SETTINGS["default_steps"],
                file=file
            )
        )
    
    # Process with limited concurrency
    for i, task in enumerate(tasks):
        try:
            result = await task
            results.append({
                "index": i,
                "filename": files[i].filename,
                "status": "success"
            })
        except Exception as e:
            errors.append({
                "index": i,
                "filename": files[i].filename,
                "error": str(e)
            })
    
    return {
        "processed": len(results),
        "failed": len(errors),
        "batch_limit": max_batch,
        "silicon_type": SYSTEM_INFO.get("silicon_type"),
        "results": results,
        "errors": errors
    }

@app.delete("/cleanup")
async def cleanup_temp_files():
    """Manual cleanup of temporary files (for maintenance)"""
    temp_dir = tempfile.gettempdir()
    cleaned = 0
    
    for item in os.listdir(temp_dir):
        if item.startswith("tmp"):
            item_path = os.path.join(temp_dir, item)
            try:
                if os.path.isdir(item_path):
                    shutil.rmtree(item_path)
                else:
                    os.remove(item_path)
                cleaned += 1
            except:
                pass
    
    return {"message": f"Cleaned {cleaned} temporary items"}

if __name__ == "__main__":
    import uvicorn
    
    print(f"Starting Qwen Image Edit API on {SYSTEM_INFO.get('silicon_type', 'Unknown System')}")
    print(f"Optimization settings: {OPTIMIZATION_SETTINGS}")
    
    uvicorn.run(app, host="0.0.0.0", port=8000)