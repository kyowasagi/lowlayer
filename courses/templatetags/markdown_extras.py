# import markdown as md
# from django import template
# from django.utils.safestring import mark_safe

# register = template.Library()


# @register.filter
# def markdown(value):
#     return mark_safe(md.markdown(value, extensions=['fenced_code', 'tables', 'nl2br']))


import markdown as md
from django import template
from django.utils.safestring import mark_safe

# register = template.Library()

# @register.filter
# def markdown(value):
#     return mark_safe(
#         md.markdown(
#             value,
#             extensions=['fenced_code', 'codehilite']
#         )
#     )


register = template.Library()

@register.filter
def markdown(value):
    return mark_safe(
        md.markdown(
            value,
            extensions=[
                'fenced_code',
                'codehilite',
                'extra'
            ],
            extension_configs={
                'codehilite': {
                    'css_class': 'highlight',
                    'use_pygments': True  # simpler, cleaner output
                }
            }
        )
    )