from django.db import migrations, models


def split_student_names(apps, schema_editor):
    Student = apps.get_model('students', 'Student')
    for student in Student.objects.all().iterator():
        parts = student.name.split()
        student.first_name = parts[0][:50] if parts else ''
        if len(parts) > 2:
            student.middle_name = parts[1][:2]
            student.last_name = ' '.join(parts[2:])[:50]
        elif len(parts) == 2:
            student.middle_name = ''
            student.last_name = parts[1][:50]
        else:
            student.middle_name = ''
            student.last_name = None
        student.save(
            update_fields=['first_name', 'middle_name', 'last_name']
        )


class Migration(migrations.Migration):

    dependencies = [
        ('students', '0003_student_student_id_student_year_level_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='student',
            name='first_name',
            field=models.CharField(default='', max_length=50),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='student',
            name='middle_name',
            field=models.CharField(blank=True, default='', max_length=2),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='student',
            name='last_name',
            field=models.CharField(blank=True, max_length=50, null=True),
        ),
        migrations.RunPython(split_student_names, migrations.RunPython.noop),
        migrations.RemoveField(
            model_name='student',
            name='name',
        ),
        migrations.AlterField(
            model_name='student',
            name='email',
            field=models.EmailField(max_length=254, unique=True),
        ),
        migrations.CreateModel(
            name='Teacher',
            fields=[
                (
                    'id',
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name='ID',
                    ),
                ),
                ('first_name', models.CharField(max_length=50)),
                ('middle_name', models.CharField(blank=True, max_length=2)),
                ('last_name', models.CharField(blank=True, max_length=50, null=True)),
                ('employee_id', models.PositiveIntegerField(unique=True)),
                ('email', models.EmailField(max_length=254, unique=True)),
                ('department', models.CharField(max_length=100)),
                ('specialization', models.CharField(max_length=100)),
                ('contact_number', models.CharField(max_length=20)),
                ('date_hired', models.DateField()),
            ],
        ),
    ]
