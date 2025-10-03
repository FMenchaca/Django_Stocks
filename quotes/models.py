from django.db import models

class Stock(models.Model):
	ticker = models.CharField(max_length=10, default='DEFAULT')


	def __str__(self):
		return self.ticker