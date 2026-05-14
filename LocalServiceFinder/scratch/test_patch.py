import os
import sys

# Add project path to sys.path
sys.path.append(r'D:\LocalServiceFinder\LocalServiceFinder')

from django.template import context
import copy

# Monkey-patching BaseContext.__copy__
def patched_base_context_copy(self):
    # Instead of copy(super()), which fails in Python 3.14
    # we create a new instance of the same class without calling __init__
    duplicate = self.__class__.__new__(self.__class__)
    # Manually copy the dicts
    duplicate.dicts = self.dicts[:]
    return duplicate

print("Applying patch...")
context.BaseContext.__copy__ = patched_base_context_copy

try:
    from django.template import Context
    
    print("Testing Context copy...")
    ctx = Context({"test": 1})
    # Context.__copy__ calls super().__copy__(), which is now our patched version
    ctx_copy = copy.copy(ctx)
    print("Success!")
    print(f"Original dicts: {ctx.dicts}")
    print(f"Copied dicts: {ctx_copy.dicts}")
    
    # Test if RequestContext also works
    from django.test import RequestFactory
    from django.template import RequestContext
    rf = RequestFactory()
    request = rf.get('/')
    req_ctx = RequestContext(request, {"req": True})
    req_ctx_copy = copy.copy(req_ctx)
    print("RequestContext copy success!")

except Exception as e:
    print(f"Failed with error: {e}")
    import traceback
    traceback.print_exc()
