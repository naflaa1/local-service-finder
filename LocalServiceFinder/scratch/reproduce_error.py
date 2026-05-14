import os
import sys

# Add project path to sys.path
sys.path.append(r'D:\LocalServiceFinder\LocalServiceFinder')

try:
    from django.template import Context
    import copy
    
    print("Testing Context copy...")
    ctx = Context({"test": 1})
    ctx_copy = copy.copy(ctx)
    print("Success!")
except Exception as e:
    print(f"Failed with error: {e}")
    import traceback
    traceback.print_exc()
