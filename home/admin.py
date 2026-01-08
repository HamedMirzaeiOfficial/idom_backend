# from .models import *
# from django.contrib import admin


# class TagInline(admin.TabularInline):
#     model = Tag


# @admin.register(Plane)
# class PlanAdmin(admin.ModelAdmin):
#     list_display = (
#         'speed',
#         'customization',
#         'seo',
#         'custom_color',
#         'backup',
#         'delivery_time',
#         'price'
#     )
#     inlines = (TagInline, )


# @admin.register(PlanVideo)
# class PlaneVideoAdmin(admin.ModelAdmin):
#     list_display = ('plane', )


# @admin.register(PlaneRequest)
# class PlaneRequestAdmin(admin.ModelAdmin):
#     list_display = ('plane', 'phone_number')

# @admin.register(ContactUs)
# class PlaneRequestAdmin(admin.ModelAdmin):
#     list_display = ('fullname', 'phone_number')

# @admin.register(Sample)
# class SampleAdmin(admin.ModelAdmin):
#     list_display = ('name', 'desktop_picture', 'phone_picture')


# @admin.register(Article)
# class ArticleAdmin(admin.ModelAdmin):
#     list_display = ('title', 'content', 'image', 'user', 'created_at')
#     inlines = (TagInline, )


# @admin.register(AboutUs)
# class AboutUsAdmin(admin.ModelAdmin):
#     list_display = ('text', )

# @admin.register(Tag)
# class TagAdmin(admin.ModelAdmin):
#     list_display = ('plane', 'article', 'tag')

# @admin.register(HeaderDiscount)
# class HeaderDiscountAdmin(admin.ModelAdmin):
#     list_display = ('number', 'text')

# @admin.register(FistPageVideo)
# class FirstPageAdmin(admin.ModelAdmin):
#     list_display = ('video', )


# @admin.register(TeamMember)
# class TeamMemberAdmin(admin.ModelAdmin):
#     list_display = ('name', 'image', 'roll', 'instagram', 'telegram', 'linkedin',)


# @admin.register(PlaneQuestion)
# class PlaneQuestionAdmin(admin.ModelAdmin):
#     list_display = ('plane', 'question', 'answer')
