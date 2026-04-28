# -*- coding: utf-8 -*-
from __future__ import unicode_literals

import datetime
import time
import csv
import io

from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render
from django.contrib import messages

from app.models import Users, Salary_type, Salary, People, Yewu, Card, Department, SalaryHistory, ROLE_CHOICES

try:
    import openpyxl
    from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False

try:
    import xlwt
    HAS_XLWT = True
except ImportError:
    HAS_XLWT = False


def get_current_user(request):
    userid = request.session.get('userid')
    if not userid:
        return None
    try:
        return Users.objects.get(userid=userid)
    except Users.DoesNotExist:
        return None


def get_current_people(user):
    if not user:
        return None
    try:
        return People.objects.get(peopleid=user.userid)
    except People.DoesNotExist:
        return None


def require_login(view_func):
    def wrapper(request, *args, **kwargs):
        user = get_current_user(request)
        if not user:
            return HttpResponseRedirect('/login/')
        return view_func(request, *args, **kwargs)
    return wrapper


def require_role(*roles):
    def decorator(view_func):
        def wrapper(request, *args, **kwargs):
            user = get_current_user(request)
            if not user:
                return HttpResponseRedirect('/login/')
            if user.role not in roles:
                return render(request, 'login_error.html', {'error_info': '您没有权限访问此页面'})
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def main(request):
    user = get_current_user(request)
    if not user:
        return HttpResponseRedirect('/login/')
    people = get_current_people(user)
    context = {
        'user': user,
        'people': people,
        'role_name': dict(ROLE_CHOICES).get(user.role, user.role),
    }
    return render(request, 'main.html', context)


def login(request):
    if request.method == 'POST':
        userid = request.POST.get('userid', '').strip()
        password = request.POST.get('password', '').strip()
        
        try:
            user = Users.objects.get(userid=userid)
            if user.password == password:
                try:
                    people = People.objects.get(peopleid=userid)
                    request.session['userid'] = userid
                    request.session['username'] = people.name
                    request.session['role'] = user.role
                    return HttpResponseRedirect('/main/')
                except People.DoesNotExist:
                    return render(request, 'login_error.html', {'error_info': '用户信息不存在'})
            else:
                return render(request, 'login_error.html', {'error_info': '密码错误'})
        except Users.DoesNotExist:
            return render(request, 'login_error.html', {'error_info': '用户不存在'})
    
    return render(request, 'login.html')


def register(request):
    if request.method == 'GET' and 'userid' in request.GET:
        userid = request.GET.get('userid', '').strip()
        password = request.GET.get('password', '').strip()
        password_confirm = request.GET.get('password1', '').strip()
        
        if password != password_confirm:
            return render(request, 'login_error.html', {'error_info': '两次密码不一致'})
        
        if not People.objects.filter(peopleid=userid).exists():
            return render(request, 'login_error.html', {'error_info': '该工号不存在，请先添加员工信息'})
        
        if Users.objects.filter(userid=userid).exists():
            return render(request, 'login_error.html', {'error_info': '该用户已注册'})
        
        user = Users(userid=userid, password=password, role='employee')
        user.save()
        return HttpResponseRedirect('/login/')
    
    return render(request, 'register.html')


@require_login
def chang_ps(request):
    user = get_current_user(request)
    if request.method == 'GET' and 'password' in request.GET:
        password = request.GET.get('password', '').strip()
        password_confirm = request.GET.get('password1', '').strip()
        
        if password != password_confirm or not password:
            return render(request, 'chang_ps.html', {'info': '修改失败!', 'user': user})
        
        user.password = password
        user.save()
        return HttpResponseRedirect('/login/')
    
    people = get_current_people(user)
    return render(request, 'chang_ps.html', {'user': user, 'people': people})


def login_error(request):
    return render(request, 'login_error.html')


def logout(request):
    request.session.flush()
    return HttpResponseRedirect('/login/')


@require_login
def qiandao(request):
    user = get_current_user(request)
    people = get_current_people(user)
    if not people:
        return render(request, 'login_error.html', {'error_info': '员工信息不存在'})
    
    start_hour = int(time.strftime("%H"))
    today = datetime.date.today()
    
    if Card.objects.filter(cardid=people, date=today).exists():
        context = {
            'info': '今天已经签到过了',
            'user': user,
            'people': people,
        }
        return render(request, 'main.html', context)
    
    card = Card(
        cardid=people,
        start=start_hour,
        over=0,
        date=today,
        hours=0
    )
    
    message = '签退中'
    if people.ptype_id == 1 and start_hour > 9:
        people.allsalary -= 50
        people.save()
        message = '迟到了，扣了50元'
    
    card.save()
    return render(request, 'qiantui.html', {'info': message})


@require_login
def qiantui(request):
    user = get_current_user(request)
    people = get_current_people(user)
    if not people:
        return render(request, 'login_error.html', {'error_info': '员工信息不存在'})
    
    end_hour = int(time.strftime("%H"))
    today = datetime.date.today()
    
    try:
        card = Card.objects.get(cardid=people, date=today)
    except Card.DoesNotExist:
        return render(request, 'login_error.html', {'error_info': '请先签到'})
    
    if card.hours > 0:
        context = {
            'info': '今天您已经打卡过了！',
            'user': user,
            'people': people,
        }
        return render(request, 'main.html', context)
    
    card.over = end_hour
    card.hours = max(0, end_hour - card.start)
    hours = card.hours
    
    salary_type = people.ptype
    try:
        salary = Salary.objects.get(salaryid=people)
    except Salary.DoesNotExist:
        salary = Salary(salaryid=people, hour=0, plus=0, forfeit=0, sub=0)
    
    message = '打卡完成！工作了{}小时'.format(hours)
    
    if people.ptype_id == 1:
        if hours > 8:
            overtime_pay = (hours - 8) * 50
            people.allsalary += overtime_pay
            message += '，加班费{}元'.format(overtime_pay)
        if end_hour < 18:
            people.allsalary -= 50
            salary.forfeit += 50
            message += '，早退罚款50元'
    elif people.ptype_id == 2:
        hour_pay = hours * salary_type.hour_pay
        people.allsalary += hour_pay
        message += '，小时工资{}元'.format(hour_pay)
    
    salary.hour += hours
    salary.sub = people.allsalary
    salary.save()
    card.save()
    people.save()
    
    message += '，累计工资{}元'.format(people.allsalary)
    context = {
        'info': message,
        'user': user,
        'people': people,
    }
    return render(request, 'main.html', context)


@require_login
def daka(request):
    user = get_current_user(request)
    people = get_current_people(user)
    if not people:
        return render(request, 'login_error.html', {'error_info': '员工信息不存在'})
    
    today = datetime.date.today()
    
    try:
        card = Card.objects.get(cardid=people, date=today)
        if card.hours == 0:
            return render(request, 'qiantui.html')
        else:
            context = {
                'info': '今天您已经打卡过了！',
                'user': user,
                'people': people,
            }
            return render(request, 'main.html', context)
    except Card.DoesNotExist:
        return render(request, 'qiandao.html', {'info': '打卡中！'})


@require_login
@require_role('admin', 'finance')
def permiss_yewu(request):
    user = get_current_user(request)
    people = get_current_people(user)
    
    yewu_list = Yewu.objects.all()
    
    if request.method == 'GET' and 'id' in request.GET:
        yewuid = request.GET.get('id')
        ispermiss = request.GET.get('is', '0')
        
        try:
            yewu = Yewu.objects.get(yewuid=yewuid)
            yewu.isover = True
            if ispermiss == '1':
                yewu.ispermiss = True
                try:
                    business_people = People.objects.get(peopleid=yewu.yewupeopleid.userid)
                    if business_people.ptype_id == 3:
                        salary_type = business_people.ptype
                        business_people.allsalary += salary_type.plus_pay
                        try:
                            salary = Salary.objects.get(salaryid=business_people)
                            salary.plus += salary_type.plus_pay
                            salary.sub = business_people.allsalary
                            salary.save()
                        except Salary.DoesNotExist:
                            pass
                        business_people.save()
                except People.DoesNotExist:
                    pass
            yewu.save()
        except Yewu.DoesNotExist:
            pass
    
    context = {
        'yewu_list': yewu_list,
        'user': user,
        'people': people,
    }
    return render(request, 'permiss_yewu.html', context)


@require_login
@require_role('admin', 'finance')
def pay(request):
    user = get_current_user(request)
    people = get_current_people(user)
    
    salary_list = Salary.objects.all()
    people_list = People.objects.all()
    
    for salary in salary_list:
        p = salary.salaryid
        salary.sub = p.allsalary
        salary.save()
    
    if request.method == 'POST' and 'search_salary' in request.POST:
        search_id = request.POST.get('search_salary')
        try:
            salary = Salary.objects.get(salaryid_id=search_id)
            p = salary.salaryid
            return render(request, 'show_salary.html', {
                'salary': salary,
                'people': p,
                'user': user,
            })
        except Salary.DoesNotExist:
            pass
    
    context = {
        'salary_list': salary_list,
        'people_list': people_list,
        'user': user,
        'people': people,
    }
    return render(request, 'pay.html', context)


@require_login
@require_role('admin', 'finance')
def print_pay(request):
    user = get_current_user(request)
    
    if request.method == 'GET' and 'id' in request.GET:
        people_id = request.GET.get('id')
        try:
            salary = Salary.objects.get(salaryid_id=people_id)
            p = salary.salaryid
            
            today = datetime.date.today()
            SalaryHistory.objects.create(
                people=p,
                year=today.year,
                month=today.month,
                base_salary=p.ptype.base_pay,
                hour_salary=salary.hour * p.ptype.hour_pay if p.ptype_id == 2 else 0,
                bonus=salary.plus,
                forfeit=salary.forfeit,
                total_salary=salary.sub
            )
            
            p.allsalary = 0
            p.save()
            salary.hour = 0
            salary.plus = 0
            salary.forfeit = 0
            salary.sub = 0
            salary.save()
        except Salary.DoesNotExist:
            pass
    
    return HttpResponseRedirect('/pay/')


@require_login
@require_role('admin')
def inset_people(request):
    user = get_current_user(request)
    people = get_current_people(user)
    
    departments = Department.objects.all()
    salary_types = Salary_type.objects.all()
    
    if request.method == 'POST':
        people_id = request.POST.get('id', '').strip()
        name = request.POST.get('name', '').strip()
        nation = request.POST.get('nation', '').strip()
        phone = request.POST.get('phone', '').strip()
        email = request.POST.get('email', '').strip()
        address = request.POST.get('address', '').strip()
        birthday = request.POST.get('birthday', '').strip()
        date = request.POST.get('date', '').strip()
        post_name = request.POST.get('post_name', '').strip()
        sex = request.POST.get('sex', 'M')
        dept_id = request.POST.get('department', '').strip()
        
        try:
            salary_type = Salary_type.objects.get(typename=post_name)
        except Salary_type.DoesNotExist:
            return render(request, 'insert_people.html', {
                'error': '工资类型不存在',
                'departments': departments,
                'salary_types': salary_types,
                'user': user,
                'people': people,
            })
        
        department = None
        if dept_id:
            try:
                department = Department.objects.get(deptid=int(dept_id))
            except (Department.DoesNotExist, ValueError):
                pass
        
        if People.objects.filter(peopleid=people_id).exists():
            return render(request, 'insert_people.html', {
                'error': '该工号已存在',
                'departments': departments,
                'salary_types': salary_types,
                'user': user,
                'people': people,
            })
        
        new_people = People(
            peopleid=int(people_id) if people_id.isdigit() else 0,
            name=name,
            nation=nation,
            sex=(sex == 'M'),
            phone=phone,
            email=email,
            address=address,
            birthday=birthday,
            date=date,
            ptype=salary_type,
            department=department,
            allsalary=salary_type.base_pay
        )
        new_people.save()
        
        Salary.objects.create(
            salaryid=new_people,
            hour=0,
            plus=0,
            forfeit=0,
            sub=0
        )
        
        return HttpResponseRedirect('/show_ever_people/')
    
    context = {
        'departments': departments,
        'salary_types': salary_types,
        'user': user,
        'people': people,
    }
    return render(request, 'insert_people.html', context)


@require_login
def insert_yewu(request):
    user = get_current_user(request)
    people = get_current_people(user)
    
    if request.method == 'POST':
        yewuid = request.POST.get('id', '').strip()
        title = request.POST.get('title', '').strip()
        money = request.POST.get('money', '0').strip()
        person = request.POST.get('person', '').strip()
        date = request.POST.get('date', '').strip()
        beizhu = request.POST.get('beizhu', '').strip()
        
        if Yewu.objects.filter(yewuid=yewuid).exists():
            return render(request, 'insert_yewu.html', {
                'error': '业务ID已存在',
                'user': user,
                'people': people,
            })
        
        new_yewu = Yewu(
            yewuid=int(yewuid) if yewuid.isdigit() else 0,
            yewupeopleid=user,
            title=title,
            money=float(money) if money else 0,
            person=person,
            date=date,
            beizhu=beizhu,
            ispermiss=False,
            isover=False
        )
        new_yewu.save()
        
        if user.role in ['admin', 'finance']:
            return HttpResponseRedirect('/show_ever_yewu/')
        return HttpResponseRedirect('/main/')
    
    context = {
        'user': user,
        'people': people,
    }
    return render(request, 'insert_yewu.html', context)


@require_login
def browse_ever_yewu(request):
    user = get_current_user(request)
    people = get_current_people(user)
    
    if user.role in ['admin', 'finance']:
        yewu_list = Yewu.objects.all()
    else:
        yewu_list = Yewu.objects.filter(yewupeopleid=user)
    
    if request.method == 'POST' and 'search_yewu' in request.POST:
        search_id = request.POST.get('search_yewu')
        try:
            yewu = Yewu.objects.get(yewuid=search_id)
            if user.role not in ['admin', 'finance'] and yewu.yewupeopleid != user:
                return render(request, 'login_error.html', {'error_info': '您没有权限查看此业务'})
            return render(request, 'show_yewu.html', {
                'yewu': yewu,
                'user': user,
                'people': people,
            })
        except Yewu.DoesNotExist:
            pass
    
    context = {
        'yewu_list': yewu_list,
        'user': user,
        'people': people,
    }
    return render(request, 'show_ever_yewu.html', context)


@require_login
def browse_ever_salary(request):
    user = get_current_user(request)
    people = get_current_people(user)
    
    if user.role in ['admin', 'finance']:
        salary_list = Salary.objects.all()
        people_list = People.objects.all()
    elif user.role == 'manager':
        if people and people.department:
            people_list = People.objects.filter(department=people.department)
            salary_list = Salary.objects.filter(salaryid__in=people_list)
        else:
            people_list = []
            salary_list = []
    else:
        people_list = [people] if people else []
        try:
            salary_list = [Salary.objects.get(salaryid=people)] if people else []
        except Salary.DoesNotExist:
            salary_list = []
    
    for salary in salary_list:
        p = salary.salaryid
        salary.sub = p.allsalary
        salary.save()
    
    if request.method == 'POST' and 'search_salary' in request.POST:
        search_id = request.POST.get('search_salary')
        try:
            salary = Salary.objects.get(salaryid_id=search_id)
            p = salary.salaryid
            
            if user.role == 'manager':
                if people and people.department and p.department != people.department:
                    return render(request, 'login_error.html', {'error_info': '您没有权限查看其他部门员工工资'})
            elif user.role == 'employee':
                if str(p.peopleid) != str(user.userid):
                    return render(request, 'login_error.html', {'error_info': '您只能查看自己的工资'})
            
            return render(request, 'show_salary.html', {
                'salary': salary,
                'people': p,
                'user': user,
            })
        except Salary.DoesNotExist:
            pass
    
    context = {
        'salary_list': salary_list,
        'people_list': people_list,
        'user': user,
        'people': people,
    }
    return render(request, 'show_ever_salary.html', context)


@require_login
def browse_ever_people(request):
    user = get_current_user(request)
    people = get_current_people(user)
    
    if user.role in ['admin', 'finance']:
        people_list = People.objects.all()
    elif user.role == 'manager':
        if people and people.department:
            people_list = People.objects.filter(department=people.department)
        else:
            people_list = []
    else:
        people_list = [people] if people else []
    
    if request.method == 'POST' and 'search_people' in request.POST:
        search_id = request.POST.get('search_people')
        try:
            p = People.objects.get(peopleid=search_id)
            
            if user.role == 'manager':
                if people and people.department and p.department != people.department:
                    return render(request, 'login_error.html', {'error_info': '您没有权限查看其他部门员工信息'})
            elif user.role == 'employee':
                if str(p.peopleid) != str(user.userid):
                    return render(request, 'login_error.html', {'error_info': '您只能查看自己的信息'})
            
            return render(request, 'show_people.html', {
                'people': p,
                'user': user,
            })
        except People.DoesNotExist:
            pass
    
    context = {
        'people_list': people_list,
        'user': user,
        'people': people,
    }
    return render(request, 'show_ever_people.html', context)


@require_login
def browse_salary(request):
    user = get_current_user(request)
    people = get_current_people(user)
    if not people:
        return render(request, 'login_error.html', {'error_info': '员工信息不存在'})
    
    try:
        salary = Salary.objects.get(salaryid=people)
    except Salary.DoesNotExist:
        salary = Salary(salaryid=people, hour=0, plus=0, forfeit=0, sub=0)
    
    context = {
        'people': people,
        'salary': salary,
        'user': user,
    }
    return render(request, 'show_salary.html', context)


@require_login
def browse_people(request):
    user = get_current_user(request)
    people = get_current_people(user)
    if not people:
        return render(request, 'login_error.html', {'error_info': '员工信息不存在'})
    
    context = {
        'people': people,
        'user': user,
    }
    return render(request, 'show_people.html', context)


@require_login
def search_people(request):
    user = get_current_user(request)
    
    if request.method == 'POST' and 'search_people' in request.POST:
        search_id = request.POST.get('search_people')
        try:
            p = People.objects.get(peopleid=search_id)
            return render(request, 'show_people.html', {
                'people': p,
                'user': user,
            })
        except People.DoesNotExist:
            pass
    
    return HttpResponseRedirect('/show_ever_people/')


@require_login
@require_role('admin', 'manager')
def update_search(request):
    user = get_current_user(request)
    people = get_current_people(user)
    return render(request, 'update_search.html', {'user': user, 'people': people})


@require_login
@require_role('admin', 'manager')
def update_people(request):
    user = get_current_user(request)
    current_people = get_current_people(user)
    departments = Department.objects.all()
    salary_types = Salary_type.objects.all()
    
    if request.method == 'GET' and 'id' in request.GET:
        people_id = request.GET.get('id')
        try:
            people = People.objects.get(peopleid=people_id)
            
            if user.role == 'manager':
                if current_people and current_people.department and people.department != current_people.department:
                    return render(request, 'login_error.html', {'error_info': '您没有权限修改其他部门员工信息'})
            
            if request.method == 'POST':
                if request.POST.get('nation', ''):
                    people.nation = request.POST.get('nation')
                if request.POST.get('phone', ''):
                    people.phone = request.POST.get('phone')
                if request.POST.get('email', ''):
                    people.email = request.POST.get('email')
                if request.POST.get('date', ''):
                    people.date = request.POST.get('date')
                if request.POST.get('address', ''):
                    people.address = request.POST.get('address')
                if request.POST.get('post_name', ''):
                    try:
                        salary_type = Salary_type.objects.get(typename=request.POST.get('post_name'))
                        people.ptype = salary_type
                    except Salary_type.DoesNotExist:
                        pass
                if request.POST.get('birthday', ''):
                    people.birthday = request.POST.get('birthday')
                if request.POST.get('department', ''):
                    try:
                        dept = Department.objects.get(deptid=int(request.POST.get('department')))
                        people.department = dept
                    except (Department.DoesNotExist, ValueError):
                        pass
                
                people.save()
                return HttpResponseRedirect('/show_ever_people/')
            
            context = {
                'people': people,
                'post': people.ptype,
                'departments': departments,
                'salary_types': salary_types,
                'user': user,
                'current_people': current_people,
            }
            return render(request, 'update_people.html', context)
        except People.DoesNotExist:
            pass
    
    return HttpResponseRedirect('/show_ever_people/')


@require_login
def details_yewu(request):
    user = get_current_user(request)
    people = get_current_people(user)
    
    if request.method == 'GET' and 'search_name' in request.GET:
        search_title = request.GET.get('search_name')
        try:
            yewu = Yewu.objects.get(title=search_title)
            if user.role not in ['admin', 'finance'] and yewu.yewupeopleid != user:
                return render(request, 'login_error.html', {'error_info': '您没有权限查看此业务'})
            return render(request, 'YEWUfull.html', {
                'yewu': yewu,
                'user': user,
                'people': people,
            })
        except Yewu.DoesNotExist:
            pass
    
    return HttpResponseRedirect('/show_ever_yewu/')


@require_login
@require_role('admin', 'finance')
def statistics(request):
    user = get_current_user(request)
    people = get_current_people(user)
    
    today = datetime.date.today()
    current_year = today.year
    current_month = today.month
    
    monthly_data = []
    for m in range(1, 13):
        histories = SalaryHistory.objects.filter(year=current_year, month=m)
        total = sum(h.total_salary for h in histories)
        count = histories.count()
        monthly_data.append({
            'month': m,
            'total': total,
            'count': count,
            'avg': total / count if count > 0 else 0
        })
    
    departments = Department.objects.all()
    dept_data = []
    for dept in departments:
        dept_people = People.objects.filter(department=dept)
        total_salary = sum(p.allsalary for p in dept_people)
        count = dept_people.count()
        dept_data.append({
            'name': dept.deptname,
            'total': total_salary,
            'count': count,
            'avg': total_salary / count if count > 0 else 0
        })
    
    salary_types = Salary_type.objects.all()
    type_data = []
    for st in salary_types:
        st_people = People.objects.filter(ptype=st)
        total_salary = sum(p.allsalary for p in st_people)
        count = st_people.count()
        type_data.append({
            'name': st.typename,
            'total': total_salary,
            'count': count,
            'base': st.base_pay,
        })
    
    total_business = Yewu.objects.filter(ispermiss=True).count()
    pending_business = Yewu.objects.filter(isover=False).count()
    total_business_amount = sum(y.money for y in Yewu.objects.filter(ispermiss=True))
    
    context = {
        'user': user,
        'people': people,
        'current_year': current_year,
        'current_month': current_month,
        'monthly_data': monthly_data,
        'dept_data': dept_data,
        'type_data': type_data,
        'total_business': total_business,
        'pending_business': pending_business,
        'total_business_amount': total_business_amount,
    }
    
    return render(request, 'statistics.html', context)


@require_login
@require_role('admin', 'finance')
def export_data(request):
    user = get_current_user(request)
    people = get_current_people(user)
    departments = Department.objects.all()
    
    export_type = request.GET.get('type', 'people')
    format_type = request.GET.get('format', 'excel')
    start_date = request.GET.get('start_date', '')
    end_date = request.GET.get('end_date', '')
    dept_id = request.GET.get('department', '')
    
    if request.method == 'GET' and 'export' in request.GET:
        return _do_export(request, export_type, format_type, start_date, end_date, dept_id)
    
    context = {
        'user': user,
        'people': people,
        'departments': departments,
        'export_type': export_type,
        'format_type': format_type,
    }
    return render(request, 'export.html', context)


def _do_export(request, export_type, format_type, start_date, end_date, dept_id):
    if export_type == 'people':
        queryset = People.objects.all()
        if dept_id:
            queryset = queryset.filter(department_id=dept_id)
        
        data = []
        headers = ['工号', '姓名', '性别', '部门', '职位类型', '电话', '邮箱', '地址', '出生日期', '入职日期', '累计工资']
        for p in queryset:
            data.append([
                p.peopleid,
                p.name,
                '男' if p.sex else '女',
                p.department.deptname if p.department else '未分配',
                p.ptype.typename if p.ptype else '',
                p.phone,
                p.email,
                p.address,
                str(p.birthday),
                str(p.date),
                p.allsalary
            ])
        filename = '员工信息导出'
    
    elif export_type == 'salary':
        queryset = Salary.objects.all()
        if dept_id:
            queryset = queryset.filter(salaryid__department_id=dept_id)
        
        data = []
        headers = ['工号', '姓名', '部门', '职位类型', '工作小时', '提成', '罚款', '实发工资']
        for s in queryset:
            p = s.salaryid
            data.append([
                p.peopleid,
                p.name,
                p.department.deptname if p.department else '未分配',
                p.ptype.typename if p.ptype else '',
                s.hour,
                s.plus,
                s.forfeit,
                s.sub
            ])
        filename = '工资信息导出'
    
    elif export_type == 'business':
        queryset = Yewu.objects.all()
        if start_date:
            queryset = queryset.filter(date__gte=start_date)
        if end_date:
            queryset = queryset.filter(date__lte=end_date)
        
        data = []
        headers = ['业务ID', '业务名称', '负责人ID', '负责人', '金额', '日期', '是否审核', '是否通过', '备注']
        for y in queryset:
            data.append([
                y.yewuid,
                y.title,
                y.yewupeopleid.userid,
                y.person,
                y.money,
                str(y.date),
                '是' if y.isover else '否',
                '是' if y.ispermiss else '否',
                y.beizhu or ''
            ])
        filename = '业务记录导出'
    
    elif export_type == 'history':
        queryset = SalaryHistory.objects.all()
        if start_date:
            try:
                year, month = map(int, start_date.split('-'))
                queryset = queryset.filter(year__gte=year)
            except:
                pass
        if end_date:
            try:
                year, month = map(int, end_date.split('-'))
                queryset = queryset.filter(year__lte=year)
            except:
                pass
        
        data = []
        headers = ['员工ID', '姓名', '年份', '月份', '基本工资', '小时工资', '提成/奖金', '罚款', '总工资']
        for h in queryset:
            data.append([
                h.people.peopleid,
                h.people.name,
                h.year,
                h.month,
                h.base_salary,
                h.hour_salary,
                h.bonus,
                h.forfeit,
                h.total_salary
            ])
        filename = '工资历史记录导出'
    
    else:
        return HttpResponse('未知的导出类型')
    
    if format_type == 'csv':
        return _export_csv(data, headers, filename)
    else:
        return _export_excel(data, headers, filename)


def _export_csv(data, headers, filename):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="{}.csv"'.format(filename)
    
    response.write('\xEF\xBB\xBF')
    writer = csv.writer(response)
    writer.writerow(headers)
    for row in data:
        writer.writerow(row)
    
    return response


def _export_excel(data, headers, filename):
    if HAS_OPENPYXL:
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = filename[:31]
        
        header_font = Font(bold=True, size=12)
        header_fill = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
        header_alignment = Alignment(horizontal='center', vertical='center')
        
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment
            cell.border = thin_border
            ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = 15
        
        for row_idx, row_data in enumerate(data, 2):
            for col_idx, value in enumerate(row_data, 1):
                cell = ws.cell(row=row_idx, column=col_idx, value=value)
                cell.border = thin_border
                cell.alignment = Alignment(horizontal='center')
        
        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = 'attachment; filename="{}.xlsx"'.format(filename)
        wb.save(response)
        return response
    
    elif HAS_XLWT:
        wb = xlwt.Workbook(encoding='utf-8')
        ws = wb.add_sheet(filename[:31])
        
        header_style = xlwt.XFStyle()
        header_style.font.bold = True
        header_style.font.height = 240
        header_style.alignment.horz = xlwt.Alignment.HORZ_CENTER
        header_style.alignment.vert = xlwt.Alignment.VERT_CENTER
        
        for col, header in enumerate(headers):
            ws.write(0, col, header, header_style)
            ws.col(col).width = 4000
        
        for row_idx, row_data in enumerate(data, 1):
            for col_idx, value in enumerate(row_data):
                ws.write(row_idx, col_idx, value)
        
        response = HttpResponse(content_type='application/ms-excel')
        response['Content-Disposition'] = 'attachment; filename="{}.xls"'.format(filename)
        wb.save(response)
        return response
    
    else:
        return _export_csv(data, headers, filename)


@require_login
@require_role('admin')
def department_manage(request):
    user = get_current_user(request)
    people = get_current_people(user)
    
    if request.method == 'POST':
        deptid = request.POST.get('deptid', '').strip()
        deptname = request.POST.get('deptname', '').strip()
        description = request.POST.get('description', '').strip()
        
        if deptid and deptname:
            if Department.objects.filter(deptid=deptid).exists():
                dept = Department.objects.get(deptid=deptid)
                dept.deptname = deptname
                dept.description = description
                dept.save()
            else:
                Department.objects.create(
                    deptid=int(deptid) if deptid.isdigit() else 0,
                    deptname=deptname,
                    description=description
                )
    
    departments = Department.objects.all()
    context = {
        'user': user,
        'people': people,
        'departments': departments,
    }
    return render(request, 'department_manage.html', context)


@require_login
@require_role('admin')
def user_role_manage(request):
    user = get_current_user(request)
    people = get_current_people(user)
    
    if request.method == 'POST' and 'userid' in request.POST:
        userid = request.POST.get('userid', '').strip()
        new_role = request.POST.get('role', 'employee').strip()
        
        try:
            target_user = Users.objects.get(userid=userid)
            if new_role in [r[0] for r in ROLE_CHOICES]:
                target_user.role = new_role
                target_user.save()
        except Users.DoesNotExist:
            pass
    
    users = Users.objects.all()
    user_people = {}
    for u in users:
        try:
            p = People.objects.get(peopleid=u.userid)
            user_people[u.userid] = p
        except People.DoesNotExist:
            user_people[u.userid] = None
    
    context = {
        'user': user,
        'people': people,
        'users': users,
        'user_people': user_people,
        'ROLE_CHOICES': ROLE_CHOICES,
    }
    return render(request, 'user_role_manage.html', context)
