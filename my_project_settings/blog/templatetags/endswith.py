from django import template

register = template.Library()

@register.filter(name='endswith')
def endswith(value,arg):
    """检查字符串以指定后最节后"""
    return str(value).lower().endswith(str(arg).lower())