from django import template

register = template.Library()


@register.filter
def kes(value):
    if value is None:
        return "KES 0.00"
    return f"KES {value:,.2f}"


@register.filter
def get_item(mapping, key):
    if mapping is None:
        return None
    return mapping.get(key)
