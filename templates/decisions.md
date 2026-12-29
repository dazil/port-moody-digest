# What {{ site.municipality }} council decided

Regular Council decisions, newest first. Descriptions are AI-written from the City of {{ site.municipality }}'s published Council Highlights and automatically checked against them. The City's minutes are the official record. Published by {{ site.name }} ({{ site.base_url }}), which is independent of the City.
{% for m in decided %}

## {{ m.local|longday }}, {{ m.local.year }}: {{ m.name }}

Meeting page: {{ site.base_url }}/meetings/{{ m.id }}/

{% for d in m.decisions %}
- **{{ d.title }}**{% if d.text %}: {{ d.text }}{% endif %}

{% endfor %}
{% endfor %}
