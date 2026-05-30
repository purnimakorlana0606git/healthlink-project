from django import template 
register=template.Library()
@register.filter
def get_item(value,arg):
    print(f"get_item called with type(value): {type(value)}")
    if isinstance(value, dict):
        return value.get(arg,0)
    return None