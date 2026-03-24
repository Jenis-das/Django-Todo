from django.db import models
from django.contrib.auth.models import User

class TODO(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=100, null= False)
    description = models.TextField()
    is_completed = models.BooleanField(default=False)
    created_at = models.DateField(auto_now_add=True)
    # slug = models.SlugField(max_length=150,unique=False, null=True, blank=True)

    class Meta:
        db_table = "TODO"

    def __str__(self):
        return self.title 
