from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Advertisement, AdvertisementStatusChoices

class UserSerializer(serializers.ModelSerializer):
    """Serializer для пользователя."""
    class Meta:
        model = User
        fields = ('id', 'username', 'first_name', 'last_name',)

class AdvertisementSerializer(serializers.ModelSerializer):
    """Serializer для объявления."""
    creator = UserSerializer(read_only=True)

    class Meta:
        model = Advertisement
        fields = ('id', 'title', 'description', 'creator', 'status', 'created_at',)

    def create(self, validated_data):
        """Метод для создания"""
        # Проставляем автора из текущего запроса
        validated_data["creator"] = self.context["request"].user
        return super().create(validated_data)

    def validate(self, data):
        """Метод для валидации. Вызывается при создании и обновлении."""
        
        # Проверяем количество открытых объявлений только при создании 
        # или при переводе объявления в статус OPEN
        status = data.get('status') or self.instance.status if self.instance else data.get('status', 'OPEN')
        
        if status == AdvertisementStatusChoices.OPEN:
            user = self.context['request'].user
            open_ads_count = Advertisement.objects.filter(
                creator=user, 
                status=AdvertisementStatusChoices.OPEN
            ).count()
            
            # Если это создание нового объявления
            if not self.instance and open_ads_count >= 10:
                raise serializers.ValidationError("У вас не может быть больше 10 открытых объявлений.")
            
            # Если это обновление существующего (меняем статус на OPEN)
            if self.instance and self.instance.status != AdvertisementStatusChoices.OPEN and open_ads_count >= 10:
                raise serializers.ValidationError("Превышен лимит открытых объявлений.")

        return data