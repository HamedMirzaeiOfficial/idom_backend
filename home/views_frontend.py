from django.shortcuts import render
from .models import HeaderDiscount, FistPageVideo, AboutUs, TeamMember, Sample


def home_page(request):
    """Render the main homepage"""
    context = {
        'header_discount': HeaderDiscount.objects.last(),
        'first_page_video': FistPageVideo.objects.last(),
        'about_us': AboutUs.objects.last(),
        'team_members': TeamMember.objects.all()[:6],
        'samples': Sample.objects.all()[:6],
    }
    return render(request, 'home/index.html', context)

