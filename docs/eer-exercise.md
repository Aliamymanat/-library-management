# تمرین مشترک EER: ابرنوع Resource

هر منبع دقیقاً یکی از «اتاق» یا «دستگاه» است: **مشارکت کل** و **زیرنوع‌های جدا** (total, disjoint).

```mermaid
flowchart TD
    R["Resource<br/>resource_id (PK), label"] ===|کل| D(("d"))
    D --- Room["Room<br/>seats"]
    D --- Device["Device<br/>serial_no"]
```

    Resource(resource_id PK, label)
    Room(resource_id PK/FK → Resource, seats)
    Device(resource_id PK/FK → Resource, serial_no)

| حالت | Resource | Room | Device | نتیجه |
|---|---|---|---|---|
| مجاز | (7, 'کلاس ۱۰۱') | (7, 30) | — | دقیقاً یک زیرنوع |
| نقض جدایی | (7, 'کلاس ۱۰۱') | (7, 30) | (7, 'SN-55') | هر دو زیرنوع |
| نقض پوشش کل | (7, 'کلاس ۱۰۱') | — | — | هیچ زیرنوعی |

کلید خارجی فقط تضمین می‌کند هر Room یا Device یک Resource داشته باشد. وجود «دقیقاً یک» زیرنوع نیاز به بررسی چند جدول (در برنامه یا با trigger) دارد.

پرس‌وجوی کشف نقض:

```sql
SELECT r.resource_id
FROM Resource r
LEFT JOIN Room m ON m.resource_id = r.resource_id
LEFT JOIN Device d ON d.resource_id = r.resource_id
WHERE (m.resource_id IS NULL) = (d.resource_id IS NULL);
```
