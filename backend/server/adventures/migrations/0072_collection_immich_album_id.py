from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('adventures', '0071_alter_collectionitineraryitem_unique_together_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='collection',
            name='immich_album_id',
            field=models.CharField(blank=True, max_length=255, null=True),
        ),
    ]
