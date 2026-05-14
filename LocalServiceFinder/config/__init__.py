"""Package initializer for Django config package.

This file is imported before `config.settings` is loaded, so it is a good
place to apply early compatibility patches when a Django platform bug is
exposed by the runtime environment.
"""

from __future__ import annotations

import inspect
import sys

try:
    from django.template import context
except Exception:
    context = None

if context is not None:
    BaseContext = getattr(context, "BaseContext", None)
    if BaseContext is not None:
        copy_method = getattr(BaseContext, "__copy__", None)
        if copy_method is not None:
            try:
                source = inspect.getsource(copy_method)
            except (OSError, TypeError, IOError):
                source = ""

            # Python 3.14 changed how super() proxy objects expose copy hooks.
            # Django 5.0.6's BaseContext.__copy__ uses copy(super()), which fails
            # with AttributeError('super object has no attribute dicts').
            if "copy(super())" in source or sys.version_info >= (3, 14):
                def patched_basecontext_copy(self):
                    duplicate = self.__class__.__new__(self.__class__)
                    duplicate.__dict__.update(self.__dict__)
                    duplicate.dicts = self.dicts[:]
                    return duplicate

                BaseContext.__copy__ = patched_basecontext_copy

                try:
                    from django.template.context import RequestContext
                except Exception:
                    RequestContext = None

                if RequestContext is not None:
                    original_bind_template = RequestContext.bind_template

                    def patched_requestcontext_bind_template(self, template):
                        if not hasattr(self, "_processors_index"):
                            self._processors_index = len(self.dicts)
                            self.dicts.append({})
                        return original_bind_template(self, template)

                    RequestContext.bind_template = patched_requestcontext_bind_template

                    original_requestcontext_new = RequestContext.new

                    def patched_requestcontext_new(self, values=None):
                        new_context = original_requestcontext_new(self, values)
                        if not hasattr(new_context, "template"):
                            new_context.template = None
                        if not hasattr(new_context, "template_name"):
                            new_context.template_name = "unknown"
                        if not hasattr(new_context, "_processors_index"):
                            new_context._processors_index = len(new_context.dicts)
                            new_context.dicts.append({})
                        return new_context

                    RequestContext.new = patched_requestcontext_new
