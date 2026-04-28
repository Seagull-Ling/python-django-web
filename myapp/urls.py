# -*- coding: utf-8 -*-
from __future__ import unicode_literals

try:
    from django.urls import include, path, re_path
except ImportError:
    from django.conf.urls import include, url as re_path

from django.contrib import admin
from app.views import (
    login, main, register, logout, chang_ps, login_error,
    daka, qiandao, qiantui,
    inset_people, browse_ever_people, browse_people, search_people, update_search, update_people,
    insert_yewu, browse_ever_yewu, details_yewu, permiss_yewu,
    browse_salary, browse_ever_salary, pay, print_pay,
    statistics, export_data, department_manage, user_role_manage,
)
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    re_path(r'^admin/', admin.site.urls),
    
    re_path(r'^login/$', login, name='login'),
    re_path(r'^register/$', register, name='register'),
    re_path(r'^logout/$', logout, name='logout'),
    re_path(r'^chang_ps/$', chang_ps, name='chang_ps'),
    re_path(r'^login_error/$', login_error, name='login_error'),
    re_path(r'^main/$', main, name='main'),
    re_path(r'^$', login),
    
    re_path(r'^daka/$', daka, name='daka'),
    re_path(r'^qiandao/$', qiandao, name='qiandao'),
    re_path(r'^qiantui/$', qiantui, name='qiantui'),
    
    re_path(r'^insert_people/$', inset_people, name='insert_people'),
    re_path(r'^show_people/$', browse_people, name='show_people'),
    re_path(r'^show_ever_people/$', browse_ever_people, name='show_ever_people'),
    re_path(r'^search_people/$', search_people, name='search_people'),
    re_path(r'^update_search/$', update_search, name='update_search'),
    re_path(r'^update_people/$', update_people, name='update_people'),
    
    re_path(r'^insert_yewu/$', insert_yewu, name='insert_yewu'),
    re_path(r'^show_ever_yewu/$', browse_ever_yewu, name='show_ever_yewu'),
    re_path(r'^permiss_yewu/$', permiss_yewu, name='permiss_yewu'),
    re_path(r'^details_yewu/$', details_yewu, name='details_yewu'),
    
    re_path(r'^show_salary/$', browse_salary, name='show_salary'),
    re_path(r'^show_ever_salary/$', browse_ever_salary, name='show_ever_salary'),
    re_path(r'^pay/$', pay, name='pay'),
    re_path(r'^print_pay/$', print_pay, name='print_pay'),
    
    re_path(r'^statistics/$', statistics, name='statistics'),
    re_path(r'^export/$', export_data, name='export_data'),
    re_path(r'^department_manage/$', department_manage, name='department_manage'),
    re_path(r'^user_role_manage/$', user_role_manage, name='user_role_manage'),
] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
