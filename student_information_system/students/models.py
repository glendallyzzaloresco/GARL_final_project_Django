from django.db import models


class Student(models.Model):
    first_name = models.CharField(max_length=50)
    middle_name = models.CharField(max_length=2, blank=True)
    last_name = models.CharField(max_length=50, null=True, blank=True)
    age = models.IntegerField()
    course = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    year_level = models.IntegerField(
        default=1,
    )
    student_id = models.CharField(
        max_length=10,
        unique=True,
        null=True,
    )

    @property
    def full_name(self):
        return " ".join(
            part for part in (self.first_name, self.middle_name, self.last_name)
            if part
        )


class Teacher(models.Model):
    first_name = models.CharField(max_length=50)
    middle_name = models.CharField(max_length=2, blank=True)
    last_name = models.CharField(max_length=50, null=True, blank=True)
    employee_id = models.PositiveIntegerField(unique=True)
    email = models.EmailField(unique=True)
    department = models.CharField(max_length=100)
    specialization = models.CharField(max_length=100)
    contact_number = models.CharField(max_length=20)
    date_hired = models.DateField()

    @property
    def full_name(self):
        return " ".join(
            part for part in (self.first_name, self.middle_name, self.last_name)
            if part
        )

