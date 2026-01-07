from .models import *
from django.shortcuts import get_object_or_404
from drf_yasg.utils import swagger_auto_schema
from rest_framework.response import Response
from rest_framework.views import APIView
from .paginator import CustomPagination
from rest_framework import serializers
from rest_framework import status
from drf_yasg import openapi


class QuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlaneQuestion
        fields = ('question', 'answer')


class PlanListView(APIView):
    class TagSerializer(serializers.ModelSerializer):
        class Meta:
            model = Tag
            fields = ('tag',)

    class OutPutSerializer(serializers.ModelSerializer):
        tag = serializers.SerializerMethodField()

        class Meta:
            model = Plane
            fields = '__all__'
            depth = 1
            ref_name = 'PlaneListSerializer'

        def get_tag(self, obj):
            plane = obj.planes.all()
            return PlanListView.TagSerializer(plane, many=True).data


    @swagger_auto_schema(
        operation_description='لیست پلن هارو پر میگرداند',
        responses={200: openapi.Response('Success', OutPutSerializer)},
    )
    def get(self, request):
        planes = Plane.objects.all()
        data = self.OutPutSerializer(instance=planes, many=True)

        new_data = data.data

        return Response(data.data, status=status.HTTP_200_OK)


class PlanDetailView(APIView):


    class TagSerializer(serializers.ModelSerializer):
        class Meta:
            model = Tag
            fields = ('tag',)

    class VideoOutputSerializer(serializers.ModelSerializer):
        class Meta:
            model = PlanVideo
            fields = '__all__'

            ref_name = 'VideoSerializer'


    class PlaneOutPutSerializer(serializers.ModelSerializer):
        questions = serializers.SerializerMethodField()

        class Meta:
            model = Plane
            fields = '__all__'
            ref_name = 'PlaneSerializer'

        def get_questions(self, obj):
            p_q = obj.plan_questions.all()
            return QuestionSerializer(instance=p_q, many=True).data

    @swagger_auto_schema(operation_description='با گرفتن ای دی یک مثاله اونو برمیگردونه')
    def get(self, request, id):
        plane = Plane.objects.get(id=id)
        tags = plane.planes.all()

        try:
            plane_video = PlanVideo.objects.get(plane=plane)
            plane_data = self.PlaneOutPutSerializer(instance=plane)
            video_data = self.VideoOutputSerializer(instance=plane_video)
            tag_data = self.TagSerializer(instance=tags, many=True)

            new_plane_data = plane_data.data
            new_plane_data['video'] = video_data.data['video']
            new_plane_data['tags'] = tag_data.data
            return Response(new_plane_data, status=status.HTTP_200_OK)
        except:
            plane_data = self.PlaneOutPutSerializer(instance=plane)
            tag_data = self.TagSerializer(instance=tags, many=True)

            new_plane_data = plane_data.data
            new_plane_data['tags'] = tag_data.data
            return Response(new_plane_data, status=status.HTTP_200_OK)

class PlaneCreateRequestView(APIView):

    class InputSerializer(serializers.Serializer):
        id = serializers.CharField()
        phone_number = serializers.CharField()

        class Meta:
            ref_name = 'PlaneCreateSerializer'

    @swagger_auto_schema(
        operation_description='یک درخواست پلن توی دیتابیس میسازه',
        request_body=InputSerializer,
        responses={200: openapi.Response('request created!', )},
    )
    def post(self, request):
        data = self.InputSerializer(data=request.data)
        data.is_valid(raise_exception=True)

        plane = Plane.objects.get(id=data.validated_data['id'])
        PlaneRequest.objects.create(plane=plane, phone_number=data.validated_data['phone_number'])

        return Response({'message': 'request created!'}, status=status.HTTP_201_CREATED)


class ContactUsView(APIView):

    class InputSerializer(serializers.Serializer):
        fullname = serializers.CharField()
        phone_number = serializers.CharField()
        text = serializers.CharField()

        class Meta:
            ref_name = 'ContactUsSerializer'

    @swagger_auto_schema(
        operation_description='یک درخواست تماس با ما میسازه',
        request_body=InputSerializer,
        responses={200: openapi.Response('contact us created!', )},
    )
    def post(self, request):
        data = self.InputSerializer(data=request.data)
        data.is_valid(raise_exception=True)

        ContactUs.objects.create(
            fullname=data.validated_data['fullname'],
            phone_number=data.validated_data['phone_number'],
            text=data.validated_data['text'],
        )

        return Response({'message': 'contact us created!'}, status=status.HTTP_201_CREATED)


class ArticleListView(APIView):
    pagination_class = CustomPagination

    class TagSerializer(serializers.ModelSerializer):
        class Meta:
            model = Tag
            fields = ('tag',)

    class InputSerializer(serializers.Serializer):
        tags = serializers.ListField(
            child=serializers.CharField()
        )

    class OutPutSerializer(serializers.ModelSerializer):
        user = serializers.CharField(source='user.username', read_only=True)
        tag = serializers.SerializerMethodField()
        class Meta:
            model = Article
            fields = '__all__'
            ref_name = 'ArticleListSerializer'

        def get_tag(self, obj):
            plane = obj.articles.all()
            return PlanListView.TagSerializer(plane, many=True).data


    @swagger_auto_schema(
        operation_description='لیست مقاله هارو برمیگرداند',
        responses={200: openapi.Response('Success', OutPutSerializer)},
    )
    def get(self, request):
        tags = request.query_params.getlist('tags', [])

        if tags:
            articles = Article.objects.filter(articles__tag__in=tags).distinct()
        else:
            articles = Article.objects.all()

        paginator = self.pagination_class()
        paginated_articles = paginator.paginate_queryset(articles, request)

        data = self.OutPutSerializer(instance=paginated_articles, many=True)
        response = paginator.get_paginated_response(data.data)

        total_pages = paginator.page.paginator.num_pages
        response.data['total_pages'] = total_pages

        return response

class ArticleDetailView(APIView):

    class TagSerializer(serializers.ModelSerializer):
        class Meta:
            model = Tag
            fields = ('tag',)

    class OutPutSerializer(serializers.ModelSerializer):
        user = serializers.CharField(source='user.username', read_only=True)

        class Meta:
            model = Article
            fields = '__all__'
            ref_name = 'ArticleDetailSerializer'

    @swagger_auto_schema(
        operation_description='با گرفتن ای دی یک مثاله اطلاعات آنرا برمی‌گرداند',
        responses={200: openapi.Response('Success', OutPutSerializer)},
    )
    def get(self, request, id):
        article = Article.objects.get(id=id)
        tags = article.articles.all()
        data = self.OutPutSerializer(instance=article)
        tag_data = self.TagSerializer(instance=tags, many=True)

        new_data = data.data
        new_data['tag']=tag_data.data
        return Response(new_data, status=status.HTTP_200_OK)


class AboutUsView(APIView):

    class OutPutSerializer(serializers.ModelSerializer):

        class Meta:
            model = AboutUs
            fields = '__all__'
            ref_name = 'AboutUsSerializer'


    @swagger_auto_schema(
        operation_description='اطلاعات آخرین صفحه درباره ما را برمی‌گرداند',
        responses={200: openapi.Response('Success', OutPutSerializer)},
    )
    def get(self, request):
        about_us = AboutUs.objects.last()
        data = self.OutPutSerializer(instance=about_us)
        return Response(data.data, status=status.HTTP_200_OK)


class FistPageVideoView(APIView):

    class OutPutSerializer(serializers.ModelSerializer):
        class Meta:
            model = FistPageVideo
            fields = '__all__'
            ref_name = 'FistPageVideoSerializer'

    @swagger_auto_schema(
        operation_description='آخرین ویدیو صفحه اول را برمی‌گرداند',
        responses={200: openapi.Response('Success', OutPutSerializer)},
    )
    def get(self, request):
        fist_page_video = FistPageVideo.objects.last()
        data = self.OutPutSerializer(instance=fist_page_video)
        return Response(data.data, status=status.HTTP_200_OK)


class SampleView(APIView):

    class OutPutSerializer(serializers.ModelSerializer):
        class Meta:
            model = Sample
            fields = '__all__'
            ref_name = 'SampleSerializer'

    @swagger_auto_schema(
        operation_description='لیست نمونه‌ها را برمی‌گرداند یا با گرفتن ای دی یک نمونه خاص را برمی‌گرداند',
        manual_parameters=[
            openapi.Parameter('id', openapi.IN_QUERY, description="ID of the sample", type=openapi.TYPE_INTEGER)
        ],
        responses={200: openapi.Response('Success', OutPutSerializer(many=True))},
    )
    def get(self, request, id=None):
        if id:
            sample = Sample.objects.get(id=id)
            data = self.OutPutSerializer(instance=sample)
        else:
            samples = Sample.objects.all()
            data = self.OutPutSerializer(instance=samples, many=True)

        return Response(data.data, status=status.HTTP_200_OK)


class HeaderDiscountView(APIView):

    class OutPutSerializer(serializers.ModelSerializer):
        class Meta:
            model = HeaderDiscount
            fields = '__all__'
            ref_name = 'HeaderDiscountSerializer'

    @swagger_auto_schema(
        operation_description='آخرین تخفیف هدر را برمی‌گرداند',
        responses={200: openapi.Response('Success', OutPutSerializer)},
    )
    def get(self, request):
        header_discount = HeaderDiscount.objects.last()
        data = self.OutPutSerializer(instance=header_discount)
        return Response(data.data, status=status.HTTP_200_OK)


class TeamMemberListDetailView(APIView):
    class OutPutSerializer(serializers.ModelSerializer):
        class Meta:
            model = TeamMember
            fields = '__all__'
            ref_name = 'TeamMemberSerializer'

    @swagger_auto_schema(
        operation_description='لیست یا جزئیات یک عضو تیم را برمی‌گرداند',
        manual_parameters=[
            openapi.Parameter(
                'id', openapi.IN_PATH, description="آیدی عضو تیم", type=openapi.TYPE_INTEGER
            )
        ],
        responses={200: openapi.Response('Success', OutPutSerializer(many=True))}
    )
    def get(self, request, id=None):
        if id:
            member = get_object_or_404(TeamMember, id=id)
            data = self.OutPutSerializer(instancge=member)
            return Response(data.data, status=status.HTTP_200_OK)

        members = TeamMember.objects.all()
        data = self.OutPutSerializer(instance=members, many=True)
        return Response(data.data, status=status.HTTP_200_OK)


class PlanQuestionView(APIView):

    class OutputSerializer(serializers.ModelSerializer):
        class Meta:
            model = PlaneQuestion
            fields = '__all__'

    @swagger_auto_schema(
        operation_description='جزئیات سوال خاصی از پلن را برمی‌گرداند',
        manual_parameters=[
            openapi.Parameter(
                'id', openapi.IN_PATH, description="آیدی سوال پلن", type=openapi.TYPE_INTEGER
            )
        ],
        responses={
            200: openapi.Response('Success', OutputSerializer()),
            400: openapi.Response('Bad Request', openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={'error': openapi.Schema(type=openapi.TYPE_STRING)}
            )),
            404: openapi.Response('Not Found')
        }
    )
    def get(self, request, id: int):
        if not id:
            return Response({'error': 'you should send id in url'}, status=status.HTTP_400_BAD_REQUEST)

        plane = get_object_or_404(Plane, id=id)

        pq = PlaneQuestion.objects.filter(plane=plane)

        data = self.OutputSerializer(instance=pq, many=True)
        return Response(data.data, status=status.HTTP_200_OK)
