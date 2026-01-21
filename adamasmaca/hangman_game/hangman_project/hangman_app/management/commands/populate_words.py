from django.core.management.base import BaseCommand
from hangman_project.hangman_app.models import GameWord


class Command(BaseCommand):
    help = 'Populate the database with game words'

    def handle(self, *args, **options):
        # Clear existing words
        GameWord.objects.all().delete()
        self.stdout.write(self.style.WARNING('Cleared existing words...'))

        # Easy words (Kolay)
        easy_words = [
            ('kedi', 'easy', 'Yaygın bir evcil hayvan', 'Hayvanlar'),
            ('elma', 'easy', 'Kırmızı veya yeşil bir meyve', 'Meyveler'),
            ('kalem', 'easy', 'Yazı yazmaya yarayan araç', 'Eşyalar'),
            ('masa', 'easy', 'Yemek yediğimiz mobilya', 'Eşyalar'),
            ('güneş', 'easy', 'Dünyamızı ısıtan yıldız', 'Doğa'),
            ('su', 'easy', 'Yaşam kaynağı sıvı', 'İçecekler'),
            ('araba', 'easy', 'Dört tekerlekli taşıt', 'Ulaşım'),
            ('ev', 'easy', 'İçinde yaşadığımız yer', 'Yapılar'),
            ('ağaç', 'easy', 'Dalları ve yaprakları olan bitki', 'Doğa'),
            ('ay', 'easy', 'Dünyanın uydusu', 'Uzay'),
        ]

        # Medium words (Orta)
        medium_words = [
            ('bilgisayar', 'medium', 'Elektronik işlem cihazı', 'Teknoloji'),
            ('televizyon', 'medium', 'Görüntülü kitle iletişim aracı', 'Teknoloji'),
            ('kelebek', 'medium', 'Renkli kanatlı böcek', 'Hayvanlar'),
            ('okyanus', 'medium', 'Büyük su kütlesi', 'Coğrafya'),
            ('kütüphane', 'medium', 'Kitapların bulunduğu bina', 'Eğitim'),
            ('basketbol', 'medium', 'Pota ile oynanan spor', 'Spor'),
            ('çikolata', 'medium', 'Kakao ile yapılan tatlı', 'Yiyecek'),
            ('dinozor', 'medium', 'Nesli tükenmiş büyük sürüngen', 'Hayvanlar'),
            ('bisiklet', 'medium', 'İki tekerlekli, pedallı araç', 'Ulaşım'),
            ('telefon', 'medium', 'İletişim kurmamızı sağlayan cihaz', 'Teknoloji'),
        ]

        # Hard words (Zor)
        hard_words = [
            ('muvaffakiyet', 'hard', 'Başarı anlamına gelen eski bir kelime', 'Dil'),
            ('çekoslovakya', 'hard', 'Eski bir orta Avrupa ülkesi', 'Tarih'),
            ('kaplumbağa', 'hard', 'Sırtında evi olan yavaş hayvan', 'Hayvanlar'),
            ('elektrik', 'hard', 'Cihazları çalıştıran enerji türü', 'Bilim'),
            ('üniversite', 'hard', 'Yükseköğretim kurumu', 'Eğitim'),
            ('laboratuvar', 'hard', 'Bilimsel deneylerin yapıldığı yer', 'Bilim'),
            ('procrastination', 'hard', 'Erteleme hastalığı (İngilizce kökenli)', 'Psikoloji'), # Keeping one interesting loan word or specifically 'erteleme' might be better but let's stick to standard turkish if possible. Let's swap this.
            ('profesör', 'hard', 'En yüksek rütbeli akademisyen', 'Eğitim'),
            ('mühendislik', 'hard', 'Teknik ve matematiksel tasarım alanı', 'Meslek'),
            ('rehabilitasyon', 'hard', 'İyileştirme ve tedavi süreci', 'Sağlık'),
            ('fotoğrafçılık', 'hard', 'Görüntü kaydetme sanatı', 'Sanat'),
        ]
        
        # Fixing the 'procrastination' entry to a pure Turkish hard word
        hard_words[6] = ('bilinçaltı', 'hard', 'Farkında olmadığımız zihin katmanı', 'Psikoloji')


        all_words = easy_words + medium_words + hard_words

        count = 0
        for word, difficulty, hint, category in all_words:
            obj, created = GameWord.objects.get_or_create(
                word=word,
                difficulty=difficulty,
                defaults={
                    'hint': hint,
                    'category': category,
                }
            )
            if created:
                count += 1
            else:
                 # Update validation if exists (though we deleted all, good for safety)
                 obj.hint = hint
                 obj.category = category
                 obj.save()
                 count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully added {count} Turkish words to the database'
            )
        )
