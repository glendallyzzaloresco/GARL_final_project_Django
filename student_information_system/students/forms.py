from django import forms
from django.db.models import Max
from .models import Student, Teacher


class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = [
            'first_name',
            'middle_name',
            'last_name',
            'age',
            'course',
            'email',
            'year_level',
            'student_id',
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['middle_name'].label = 'Middle name / initial'
        self.fields['middle_name'].help_text = 'Optional; up to 2 characters.'
        self.fields['age'].widget.attrs['min'] = 1
        self.fields['year_level'].widget.attrs['min'] = 1
        self.fields['student_id'].widget.attrs['placeholder'] = 'e.g. SC-23-001'
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'

    def clean_course(self):
        return self.cleaned_data['course'].strip()


class TeacherForm(forms.ModelForm):
    class Meta:
        model = Teacher
        fields = [
            'first_name',
            'middle_name',
            'last_name',
            'employee_id',
            'email',
            'department',
            'specialization',
            'contact_number',
            'date_hired',
        ]
        widgets = {
            'date_hired': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['middle_name'].label = 'Middle name / initial'
        self.fields['middle_name'].help_text = 'Optional; up to 2 characters.'
        self.fields['employee_id'].label = 'Employee ID'
        self.fields['employee_id'].widget.attrs.update({'min': 1})
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'
        if not self.instance.pk and not self.initial.get('employee_id'):
            current_max = Teacher.objects.aggregate(Max('employee_id'))[
                'employee_id__max'
            ]
            self.initial['employee_id'] = (current_max or 0) + 1