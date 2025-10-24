from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    referral_code = models.CharField(max_length=20, unique=True, blank=True, null=True)
    referrer = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='referrals')
    rank = models.IntegerField(default=1)
    wallet_balance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)

    def __str__(self):
        return str(self.username)


class Commission(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='earned_commissions')
    from_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='generated_commissions')
    level = models.IntegerField()
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    created_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} L{self.level} - {self.amount}"
