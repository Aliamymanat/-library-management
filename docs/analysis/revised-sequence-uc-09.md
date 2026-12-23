# نمودار ترتیب بازنگری‌شده UC-09

![نمودار ترتیب](revised-sequence-uc-09.png)

[نسخه قابل ویرایش](revised-sequence-uc-09.drawio) · [کلاس‌ها](design-class-diagram.md) · [قرارداد عملیات](operation-contracts.md) · [تعامل تاریخی جلسه شش](internal-sequence-uc-09.md)

مسئول کتابخانه از طریق LoanUI درخواست را ارسال می‌کند. LoanService اعتبار ورودی و وجود دانشجو و کتاب فعال را بررسی می‌کند. پس از begin، اطلاعات مرجع دوباره خوانده می‌شود و loadCopies نسخه‌ها و تاریخچه را در همان تراکنش برمی‌گرداند. در SQLite آغاز با BEGIN IMMEDIATE است. بررسی نهایی و درج در یک تراکنش انجام می‌شوند.

در حلقه، سرویس برای هر نسخه isAvailable را صدا می‌زند. این عملیات فعال بودن نسخه و کتاب و نبود امانت باز را بررسی می‌کند. در نسخه آزاد، canLoanDuring سازگاری تاریخچه را می‌سنجد. نخستین نسخه واجد شرایط انتخاب و حلقه متوقف می‌شود. مجموعه تهی به رد می‌رسد. پس از حلقه، createLoan یک شیء بدون ثبت می‌سازد و saveLoan فقط یک بار فراخوانی می‌شود.

در رد کسب‌وکاری، تراکنش باز بسته می‌شود و هیچ شیئی برای ذخیره ساخته نمی‌شود. در خطای ذخیره rollback انجام می‌شود. در خطای commit اگر تراکنش فعال باشد rollback انجام می‌شود. خطای خواندن یا آغاز نیز به رد فنی و بستن تراکنش احتمالی می‌رسد. تنها پس از commit موفق شناسه به رابط برمی‌گردد. خطاهای فنی با رد کسب‌وکاری تفاوت دارند.

## تطبیق پیام‌ها

| پیام | گیرنده و عملیات | شناسه جلسه شش | مسئولیت |
|---|---|---|---|
| J01 | LoanService.registerLoan | E01، I01 | هماهنگی |
| J02 | LoanService.validateRequest | I02 | اعتبار ورودی |
| J03 / J04 | LoanRepository.loadStudent / loadBook | I03 / I04 | خواندن مراجع |
| J05 | LoanRepository.begin | I07 / I18 | آغاز تراکنش |
| J06 | LoanRepository.loadCopies | I05 / I06 / I08 / I09 | بارگذاری داده نسخه و سابقه |
| J07 / J08 | BookCopy.isAvailable / canLoanDuring | I06 / I09، تصمیم تفصیلی جدید | تصمیم دامنه و تاریخچه |
| J09 | BookCopy.createLoan | پیش از I10 | ساخت شیء |
| J10 | LoanRepository.saveLoan | I10 / I11 / I19 | درج موقت |
| J11 | LoanRepository.commit | I12 / I13 / I20 | تأیید |
| J12 | LoanRepository.rollback | I16 / I17 | پاک‌سازی |
| پاسخ success | E02، I14 | پس از commit | شناسه قطعی |
| پاسخ rejected | E03، I15 | رد | علت قابل ترجمه |

I01 تا I20 شناسه‌های تاریخی‌اند. بارگذاری مجموعه در J06 جای انتخاب مستقیم نسخه در مخزن را می‌گیرد. تصمیم بر اساس داده بارگذاری‌شده در BookCopy انجام می‌شود. پاسخ‌های خطا در جدول خلاصه شده‌اند و متن فارسی را رابط می‌سازد.

## پیمایش طراحی

هر سناریو از داده نمونه مستقل آغاز می‌شود. شمار امانت‌ها ابتدا ۳ است.

| سناریو | مسیر | نتیجه |
|---|---|---|
| S-01 | دانشجو ۱، کتاب ۲، نسخه ۳، 2026-12-22 تا 2027-01-05 | نسخه فعال و بدون امانت باز است. سابقه بازگشت 2026-12-18 با شروع جدید سازگار است. یک ساخت، یک ذخیره و یک commit؛ موجودی ۱ به ۰. |
| S-02 | دانشجو ۲، کتاب ۱، همان تاریخ‌ها | نسخه ۱ امانت باز دانشجو ۱ و نسخه ۲ امانت باز دانشجو ۲ دارد. هر دو در J07 رد می‌شوند. rollback، بدون ساخت و ذخیره؛ موجودی و سابقه ثابت. |
| S-03 | دانشجو ۱، کتاب ۲، شروع 2026-12-22 و موعد 2026-12-21 | رد در J02، بدون مخزن یا ذخیره. |
| S-04 | دانشجو ۱، کتاب ۲، نسخه ۳، شروع 2026-12-10 و موعد 2026-12-25 | J07 درست است ولی سابقه نسخه ۳ تا 2026-12-18 ادامه دارد. J08 نادرست، رد HISTORY_CONFLICT و rollback بدون ذخیره. |
| S-05 | ورودی S-01 با خطای فرضی درج یا commit | خطای ذخیره پس از J10 به rollback و رد می‌رسد. خطای commit پس از شناسه موقت و J11، در صورت فعال بودن تراکنش rollback می‌شود. هیچ موفقیتی اعلام نمی‌شود. |

پیشنهاد مرزی تاریخچه در S-04 اجازه شروع در روز بازگشت را می‌دهد و نیازمند تأیید گروه است. امانت جدید باز است و آغاز آن نباید پیش از تاریخ بازگشت هیچ امانت قبلی باشد. این قاعده محافظه‌کارانه از هم‌پوشانی با سابقه جلوگیری می‌کند. این جدول پیمایش UML است. بررسی SQL و آزمون رگرسیون جداگانه در [بازبینی](../session07-review.md) گزارش شده‌اند.

## ردیابی مسئولیت و قرارداد

| جلسه چهار A/D | جلسه پنج داده | جلسه شش | جلسه هفت کلاس و عملیات | مسئولیت و قرارداد | شاهد |
|---|---|---|---|---|---|
| A-01 تا A-04، پیش‌شرط | Student، Book | E01، I01، I03/I04 | LoanUI، LoanService.registerLoan، LoanRepository.loadStudent/loadBook | G01/G03، OC-01 | S-01 تا S-04 |
| A-07، D-02، A-08 | loan_date، due_date، BR-06 | I02، I15 | LoanService.validateRequest | G02، OC-01 | S-03 |
| A-05، D-01، A-06 | Book.is_active، BookCopy.is_active، Loan.return_date | I05/I06، I08/I09 | LoanRepository.loadCopies، BookCopy.isAvailable | G04/G05/G06، OC-02 | S-02 |
| A-09، پیش از درج | Loan و تاریخچه BookCopy | تصمیم تفصیلی جدید | BookCopy.canLoanDuring، createLoan، Loan | G07/G08، OC-03/OC-04 | S-04، S-01 |
| A-09 تا A-11 | Loan، کلیدهای خارجی و ایندکس یکتا | I10 تا I20، E02/E03 | LoanRepository.saveLoan/commit/rollback، LoanService | G09/G10/G11، OC-01 | S-01، S-05 |

Gها در [ماتریس مسئولیت](grasp-responsibilities.md) و OCها در [قراردادها](operation-contracts.md) تعریف شده‌اند. پیام‌های I تاریخی‌اند و در [تعامل جلسه شش](internal-sequence-uc-09.md) حفظ شده‌اند. نمایش نتیجه در LoanUI با G12 انجام می‌شود.

## ممیزی پیام و عملیات

| پیام | فرستنده ← گیرنده | امضای گیرنده | نتیجه و قرارداد |
|---|---|---|---|
| J01 | LoanUI به LoanService | registerLoan(request: LoanRequest): LoanResult | OC-01 |
| J02 | LoanService به خود | validateRequest(request: LoanRequest): bool | قالب و ترتیب تاریخ |
| J03 | LoanService به LoanRepository | loadStudent(id: int): Student or None | نبود دانشجو با None |
| J04 | LoanService به LoanRepository | loadBook(id: int): Book or None | کتاب و وضعیت فعال |
| J05 | LoanService به LoanRepository | begin(): None | آغاز تراکنش نوشتن |
| J06 | LoanService به LoanRepository | loadCopies(book: Book): list[BookCopy] | تصویر نسخه و تاریخچه |
| J07 | LoanService به BookCopy | isAvailable(bookIsActive: bool): bool | OC-02 |
| J08 | LoanService به BookCopy | canLoanDuring(loanDate: date, dueDate: date): bool | OC-03 |
| J09 | LoanService به BookCopy | createLoan(student: Student, loanDate: date, dueDate: date): Loan | OC-04 |
| J10 | LoanService به LoanRepository | saveLoan(loan: Loan): int | شناسه موقت |
| J11 | LoanService به LoanRepository | commit(): None | موفقیت یا خطای دارای وضعیت تراکنش |
| J12 | LoanService به LoanRepository | rollback(): None | بستن تراکنش فعال |

شناسه‌های J03 و J04 پس از آغاز تراکنش تکرار می‌شوند تا مراجع تازه باشند. پاسخ‌های R فراخوانی نیستند. دلیل رد در مسیر بدون نامزد، با توجه به نتیجه بررسی‌ها NO_AVAILABLE_COPY یا HISTORY_CONFLICT است. بررسی‌های تاریخی و وضعیت در تصویر همان تراکنش انجام می‌شوند.
