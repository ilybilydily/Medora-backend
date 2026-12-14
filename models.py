from django.conf import settings
from django.db import models
from django.utils import timezone


class Discipline(models.Model):
    name = models.CharField(max_length=160, unique=True, verbose_name="رشته")
    slug = models.SlugField(max_length=180, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "رشته"
        verbose_name_plural = "رشته‌ها"

    def __str__(self):
        return self.name


class Course(models.Model):
    discipline = models.ForeignKey(Discipline, on_delete=models.PROTECT, related_name="courses")
    title = models.CharField(max_length=200, verbose_name="نام درس")
    slug = models.SlugField(max_length=220)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["discipline__name", "title"]
        constraints = [
            models.UniqueConstraint(fields=["discipline", "slug"], name="unique_course_slug_per_discipline")
        ]
        verbose_name = "درس"
        verbose_name_plural = "درس‌ها"

    def __str__(self):
        return f"{self.discipline} — {self.title}"


class Topic(models.Model):
    course = models.ForeignKey(Course, on_delete=models.PROTECT, related_name="topics")
    title = models.CharField(max_length=200, verbose_name="موضوع")
    slug = models.SlugField(max_length=220)
    parent = models.ForeignKey("self", null=True, blank=True, on_delete=models.PROTECT, related_name="children")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["course", "order", "title"]
        constraints = [
            models.UniqueConstraint(fields=["course", "slug"], name="unique_topic_slug_per_course")
        ]
        verbose_name = "موضوع"
        verbose_name_plural = "موضوع‌ها"

    def __str__(self):
        return f"{self.course}: {self.title}"


class Lesson(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "پیش‌نویس"
        REVIEW = "review", "در انتظار بازبینی"
        PUBLISHED = "published", "منتشرشده"

    topic = models.ForeignKey(Topic, on_delete=models.PROTECT, related_name="lessons")
    title = models.CharField(max_length=240)
    body = models.TextField(help_text="متن درسنامه؛ پیش از انتشار باید علمی بازبینی شود.")
    source_notes = models.TextField(blank=True, help_text="منابع و ارجاعات محتوا")
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.DRAFT)
    reviewed_by = models.CharField(max_length=160, blank=True, help_text="نام/مشخصات بازبین متخصص")
    reviewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["topic", "title"]
        verbose_name = "درسنامه"
        verbose_name_plural = "درسنامه‌ها"

    def __str__(self):
        return self.title


class Question(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "پیش‌نویس"
        REVIEW = "review", "در انتظار بازبینی"
        PUBLISHED = "published", "منتشرشده"

    topic = models.ForeignKey(Topic, on_delete=models.PROTECT, related_name="questions")
    stem = models.TextField(verbose_name="متن سؤال")
    explanation = models.TextField(blank=True, verbose_name="توضیح پاسخ")
    difficulty = models.PositiveSmallIntegerField(default=2, choices=[(1, "آسان"), (2, "متوسط"), (3, "دشوار")])
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.DRAFT)
    source_reference = models.TextField(blank=True, help_text="منبع/ارجاع سؤال")
    reviewed_by = models.CharField(max_length=160, blank=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["topic", "id"]
        verbose_name = "سؤال"
        verbose_name_plural = "بانک سؤال"

    def __str__(self):
        return f"سؤال {self.pk}: {self.stem[:70]}"


class QuestionOption(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name="options")
    text = models.TextField()
    order = models.PositiveSmallIntegerField(default=1)
    # پاسخ صحیح فقط در سمت سرور و پنل مدیریت نگهداری می‌شود.
    is_correct = models.BooleanField(default=False)

    class Meta:
        ordering = ["order"]
        verbose_name = "گزینه سؤال"
        verbose_name_plural = "گزینه‌های سؤال"

    def __str__(self):
        return f"گزینه {self.order} برای سؤال {self.question_id}"


class Exam(models.Model):
    title = models.CharField(max_length=220)
    description = models.TextField(blank=True)
    topics = models.ManyToManyField(Topic, blank=True, related_name="exams")
    duration_minutes = models.PositiveSmallIntegerField(default=30)
    is_published = models.BooleanField(default=False)
    questions = models.ManyToManyField(Question, blank=True, related_name="exams")

    class Meta:
        verbose_name = "آزمون"
        verbose_name_plural = "آزمون‌ها"

    def __str__(self):
        return self.title


class Attempt(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="medora_attempts")
    exam = models.ForeignKey(Exam, on_delete=models.PROTECT, related_name="attempts")
    started_at = models.DateTimeField(default=timezone.now)
    submitted_at = models.DateTimeField(null=True, blank=True)
    score = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)

    class Meta:
        ordering = ["-started_at"]
        verbose_name = "دفترچه آزمون"
        verbose_name_plural = "دفترچه‌های آزمون"

    def __str__(self):
        return f"{self.user} — {self.exam}"


class AttemptAnswer(models.Model):
    attempt = models.ForeignKey(Attempt, on_delete=models.CASCADE, related_name="answers")
    question = models.ForeignKey(Question, on_delete=models.PROTECT)
    selected_option = models.ForeignKey(QuestionOption, null=True, blank=True, on_delete=models.PROTECT)
    is_correct = models.BooleanField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["attempt", "question"], name="one_answer_per_question_per_attempt")
        ]
        verbose_name = "پاسخ کاربر"
        verbose_name_plural = "پاسخ‌های کاربران"

    def __str__(self):
        return f"پاسخ {self.question_id} در تلاش {self.attempt_id}"
