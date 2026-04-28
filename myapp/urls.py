# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.conf.urls import include, url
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
    url(r'^admin/', include(admin.site.urls)),
    
    url(r'^login/$', login, name='login'),
    url(r'^register/$', register, name='register'),
    url(r'^logout/$', logout, name='logout'),
    url(r'^chang_ps/$', chang_ps, name='chang_ps'),
    url(r'^login_error/$', login_error, name='login_error'),
    url(r'^main/$', main, name='main'),
    url(r'^$', login),
    
    url(r'^daka/$', daka, name='daka'),
    url(r'^qiandao/$', qiandao, name='qiandao'),
    url(r'^qiantui/$', qiantui, name='qiantui'),
    
    url(r'^insert_people/$', inset_people, name='insert_people'),
    url(r'^show_people/$', browse_people, name='show_people'),
    url(r'^show_ever_people/$', browse_ever_people, name='show_ever_people'),
    url(r'^search_people/$', search_people, name='search_people'),
    url(r'^update_search/$', update_search, name='update_search'),
    url(r'^update_people/$', update_people, name='update_people'),
    
    url(r'^insert_yewu/$', insert_yewu, name='insert_yewu'),
    url(r'^show_ever_yewu/$', browse_ever_yewu, name='show_ever_yewu'),
    url(r'^permiss_yewu/$', permiss_yewu, name='permiss_yewu'),
    url(r'^details_yewu/$', details_yewu, name='details_yewu'),
    
    url(r'^show_salary/$', browse_salary, name='show_salary'),
    url(r'^show_ever_salary/$', browse_ever_salary, name='show_ever_salary'),
    url(r'^pay/$', pay, name='pay'),
    url(r'^print_pay/$', print_pay, name='print_pay'),
    
    url(r'^statistics/$', statistics, name='statistics'),
    url(r'^export/$', export_data, name='export_data'),
    url(r'^department_manage/$', department_manage, name='department_manage'),
    url(r'^user_role_manage/$', user_role_manage, name='user_role_manage'),
] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
