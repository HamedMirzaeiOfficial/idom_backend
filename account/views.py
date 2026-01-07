from calendar import month
from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework import serializers
from django.contrib.auth import get_user_model
from rest_framework.response import Response

User = get_user_model()


class SimpleJWTCode(APIView):
    class TokenSerializer(serializers.Serializer):
        username = serializers.CharField()
        password = serializers.CharField()


    def post(self, request):
        data = self.TokenSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        user = User.objects.get(username=data.validated_data['username'])
        refresh = RefreshToken.for_user(user)

        return Response(
            {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }
        )

