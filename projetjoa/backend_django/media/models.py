from django.db import models


class MediaItem(models.Model):
    """Équivalent du modèle .NET : vidéo ou ebook."""
    title = models.CharField(max_length=255)
    type = models.CharField(max_length=50)  # "video" ou "ebook"
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.title
