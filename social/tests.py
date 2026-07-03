from django.test import TestCase
from django.core.exceptions import ValidationError
from django.db.utils import IntegrityError
from .models import *

class PostModelTest(TestCase):
    def division(self, num1, num2):
        if num2 == 0:
            raise ZeroDivisionError('num2 can\'t be zero')
        else:
            return num1/num2
        
    def setUp(self):
        self.user1 = User.objects.create(username='Jafar')
        self.user1.set_password('12345')
        self.user1.save()

        self.user2 = User.objects.create(username='Scarlett-Chan')
        self.user2.set_password('12345')
        self.user2.save()

        self.post = Post.objects.create(author=self.user1, description='Hey there!')


    def test_create_post(self):
        self.assertEqual(self.post.description, 'Hey there!')
        self.assertEqual(self.post.author.username, 'Jafar')
    
    def test_field_constraints(self):
        # description = '*' * 1001 
        # post = Post(author = self.user1, description=description)
        # print('\n', 'Description len = ', len(post.description))
        import math
        with self.assertRaises(IntegrityError) as cm:
            Post(description="des").save()

        # self.assertIn('division', cm.exception.message_dict) # type: ignore