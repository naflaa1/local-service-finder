import os
import sys

# Add project path to sys.path
sys.path.append(r'D:\LocalServiceFinder\LocalServiceFinder')

from django.template import context
import copy

# Monkey-patching BaseContext.__copy__
def patched_base_context_copy(self):
    duplicate = self.__class__.__new__(self.__class__)
    duplicate.__dict__.update(self.__dict__)
    duplicate.dicts = self.dicts[:]
    return duplicate

context.BaseContext.__copy__ = patched_base_context_copy

try:
    from django.template import Context
    
    print("Testing Context copy...")
    ctx = Context({"test": 1}, autoescape=False)
    ctx.template_name = "my_template"
    
    ctx_copy = copy.copy(ctx)
    print("Success!")
    print(f"Original autoescape: {ctx.autoescape}, template_name: {ctx.template_name}")
    print(f"Copied autoescape: {ctx_copy.autoescape}, template_name: {ctx_copy.template_name}")
    
    if ctx_copy.autoescape == False and ctx_copy.template_name == "my_template":
        print("Attributes preserved!")
    else:
        print("Attributes LOST!")

except Exception as e:
    print(f"Failed with error: {e}")
    import traceback
    traceback.print_exc()
