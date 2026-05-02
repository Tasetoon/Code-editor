from django.db import models
from django.contrib.auth.models import User
import uuid, random

class Room(models.Model):
    def generate_room_id():
        return str(uuid.uuid4())
    
    room_id = models.CharField(max_length=36, unique=True, default=generate_room_id)
    owner = models.ForeignKey(to=User, on_delete=models.CASCADE)

class Guest(models.Model):
    room = models.ForeignKey(to=Room, on_delete=models.CASCADE)
    name = models.CharField(max_length=20)
    color = models.CharField(max_length=100, default=f'hsl(0.50 70% 50%)')
    line = models.IntegerField(default=0)
    ch = models.IntegerField(default=0)
    is_owner = models.BooleanField(default=False)

class Document(models.Model):
    room = models.ForeignKey(to=Room, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"CodeDocument {self.id}"


def generate_room_id():
    return str(uuid.uuid4())




