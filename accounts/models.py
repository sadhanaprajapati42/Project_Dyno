from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class FoodItem(models.Model):
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=6, decimal_places=2)
    image = models.ImageField(upload_to='food_images/')
    
class CartItem(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    image_name = models.CharField(max_length=255)
    quantity = models.PositiveIntegerField(default=1)

    def image_url(self):
        return f"/static/accounts/images/{self.image_name}"

    def __str__(self):
        return f"{self.image_name} x {self.quantity}"

class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    food_name = models.CharField(max_length=100)
    food_image = models.ImageField(upload_to='order_images/', null=True, blank=True)
    price = models.DecimalField(max_digits=6, decimal_places=2)
    description = models.TextField()
    order_time = models.DateTimeField(auto_now_add=True)
    estimated_delivery = models.DurationField(default=1800)  # 30 minutes default

    def __str__(self):
        return f"Order #{self.id} - {self.food_name} for {self.user.username}"
