from parlor.models import Treatment

data = {
    'Hair Care': [('Haircut', 300, 30), ('Hair Styling', 600, 45),
                  ('Hair Treatment', 1200, 60), ('Hair Botox', 1400, 90)],
    'Makeup': [('Basic Makeup', 1000, 45), ('Party Makeup', 1500, 60),
               ('Bridal Makeup', 6000, 180), ('Engagement Makeup', 4000, 120)],
    'Nail Care': [('Manicure', 400, 30), ('Pedicure', 500, 45),
                  ('Nail Art', 600, 45), ('Nail Extensions', 1000, 90)],
    'Skin Care': [('Basic Facial', 500, 45), ('Deep Cleansing', 800, 45),
                  ('Skin Treatment', 1000, 60), ('Face Cleanup', 900, 30)],
    'Body Care': [('Swedish Massage', 1200, 60), ('Deep Tissue Massage', 1800, 60),
                  ('Aromatherapy Massage', 1600, 60), ('Hot Stone Massage', 2000, 75)],
}

for category, items in data.items():
    for name, price, minutes in items:
        Treatment.objects.update_or_create(
            category=category, name=name,
            defaults={'price': price, 'duration': minutes})