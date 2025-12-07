import os
import shutil
import stat

def test_readonly_overwrite():
    os.makedirs("test_perm", exist_ok=True)
    src = "test_perm/src.txt"
    dst = "test_perm/dst.txt"
    
    with open(src, "w") as f:
        f.write("source")
        
    # Create dst and make it read-only
    with open(dst, "w") as f:
        f.write("dest")
    
    os.chmod(dst, stat.S_IREAD) # Make read-only
    
    try:
        shutil.copy2(src, dst)
        print("Copy success")
    except PermissionError:
        print("Copy failed: Permission denied")
    except Exception as e:
        print(f"Copy failed: {e}")
        
    # Cleanup
    os.chmod(dst, stat.S_IWRITE)
    shutil.rmtree("test_perm")

if __name__ == "__main__":
    test_readonly_overwrite()
