# This file is a part of IntelOwl https://github.com/intelowlproject/IntelOwl
# See the file 'LICENSE' for copying permission.

from django.db import migrations

MODULES = [
    ("virushee.VirusheeCheckHash", "api_app.analyzers_manager.observable_analyzers"),
    ("virushee.VirusheeFileUpload", "api_app.analyzers_manager.file_analyzers"),
]


def migrate(apps, schema_editor):
    PythonModule = apps.get_model("api_app", "PythonModule")
    PeriodicTask = apps.get_model("django_celery_beat", "PeriodicTask")
    for module, base_path in MODULES:
        pm = PythonModule.objects.filter(module=module, base_path=base_path).first()
        if pm:
            task_ids = [getattr(pm, "update_task_id", None)]
            task_ids.extend(getattr(c, "health_check_task_id", None) for c in pm.analyzerconfigs.all())
            PeriodicTask.objects.filter(id__in=[t for t in task_ids if t]).delete()

            pm.analyzerconfigs.all().delete()
            pm.delete()


class Migration(migrations.Migration):
    dependencies = [
        ("api_app", "0073_alter_updatecheckstatus_last_checked_at_and_more"),
        ("analyzers_manager", "0207_remove_binaryedge_analyzer"),
        ("django_celery_beat", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(migrate, migrations.RunPython.noop),
    ]
