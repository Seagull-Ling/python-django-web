# -*- coding: utf-8 -*-

import datetime
import time
import csv
import sys
import os
import json
from datetime import date

from django.contrib import auth
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render_to_response

from app.excel_manager import (
    read_excel, write_excel, get_next_id, filter_by_field, get_by_id
)

userid = None

def get_user_by_id(uid):
    if uid is None:
        return None
    users = read_excel('users.xlsx')
    for u in users:
        if u.get('userid') == int(uid):
            return u
    return None

def get_people_by_id(pid):
    if pid is None:
        return None
    people = read_excel('people.xlsx')
    for p in people:
        if p.get('peopleid') == int(pid):
            return p
    return None

def get_salary_type_by_id(sid):
    if sid is None:
        return None
    types = read_excel('salary_types.xlsx')
    for t in types:
        if t.get('salary_typeid') == int(sid):
            return t
    return None

def get_department_by_id(did):
    if did is None:
        return None
    depts = read_excel('departments.xlsx')
    for d in depts:
        if d.get('dept_id') == int(did):
            return d
    return None

def get_salary_by_peopleid(pid):
    if pid is None:
        return None
    salaries = read_excel('salary.xlsx')
    for s in salaries:
        if s.get('salaryid_id') == int(pid):
            return s
    return None

def update_salary(pid, updates):
    salaries = read_excel('salary.xlsx')
    for s in salaries:
        if s.get('salaryid_id') == int(pid):
            s.update(updates)
            break
    write_excel('salary.xlsx', salaries, append=False)

def update_people(pid, updates):
    people = read_excel('people.xlsx')
    for p in people:
        if p.get('peopleid') == int(pid):
            p.update(updates)
            break
    write_excel('people.xlsx', people, append=False)

def update_yewu(yid, updates):
    yewus = read_excel('yewu.xlsx')
    for y in yewus:
        if y.get('yewuid') == int(yid):
            y.update(updates)
            break
    write_excel('yewu.xlsx', yewus, append=False)

def main(request):
    global userid
    u = get_user_by_id(userid)
    p = get_people_by_id(userid)
    return render_to_response('main.html', {'users': u, 'people': p})

def login(request):
    global userid
    if request.method == 'POST':
        userid = request.POST['userid'].strip()
        try:
            userid_int = int(userid)
        except:
            return render_to_response('login_error.html', {'error_info': '用户不存在'})
        
        u = get_user_by_id(userid_int)
        if not u:
            return render_to_response('login_error.html', {'error_info': '用户不存在'})
        
        p = get_people_by_id(userid_int)
        if p:
            passwd = request.POST['password'].strip()
            db_passwd = u.get('password', '')
            name = p.get('name', '')
            
            if passwd == db_passwd:
                return render_to_response("main.html", {'info': name, 'users': u, 'people': p})
            else:
                return render_to_response('login_error.html', {'error_info': '密码错误'})
        else:
            return render_to_response('login_error.html', {'error_info': '用户不存在'})
    return render_to_response('login.html')

def register(request):
    global userid
    if "userid" in request.GET:
        userid = request.GET["userid"]
        password1 = request.GET["password"]
        passwordco = request.GET["password1"]
        
        try:
            userid_int = int(userid)
        except:
            return render_to_response("login_error.html", {'error_info': '注册失败'})
        
        p = get_people_by_id(userid_int)
        if p:
            if password1 == passwordco:
                users = read_excel('users.xlsx')
                users.append({
                    'userid': userid_int,
                    'password': password1
                })
                write_excel('users.xlsx', users, append=False)
                return HttpResponseRedirect("/login/")
        return render_to_response("login_error.html", {'error_info': '注册失败'})
    return render_to_response("register.html")

def chang_ps(request):
    global userid
    if request.GET:
        userid1 = userid
        password1 = request.GET["password"]
        passwordco = request.GET["password1"]
        
        users = read_excel('users.xlsx')
        for u in users:
            if u.get('userid') == int(userid1):
                if password1 == passwordco and password1 != '':
                    u['password'] = password1
                    write_excel('users.xlsx', users, append=False)
                    return HttpResponseRedirect("/login/")
                break
        return render_to_response("chang_ps.html", {'info': '修改失败!'})
    else:
        return render_to_response("chang_ps.html")

def login_error(request):
    global userid
    return render_to_response("login_error.html")

def logout(request):
    global userid
    userid = None
    auth.logout(request)
    return HttpResponseRedirect("/login/")

def qiandao(request):
    global userid
    start = int(time.strftime("%H"))
    date_str = time.strftime("%Y-%m-%d")
    
    cards = read_excel('cards.xlsx')
    exists = False
    for c in cards:
        if c.get('cardid_id') == int(userid) and str(c.get('date')) == date_str:
            exists = True
            break
    
    if exists:
        u = get_user_by_id(userid)
        p = get_people_by_id(userid)
        return render_to_response('main.html', {'info': '已经签到过了', 'users': u, 'people': p})
    else:
        new_card = {
            'id': get_next_id('cards.xlsx', 'id'),
            'cardid_id': int(userid),
            'start': start,
            'over': 0,
            'date': date_str,
            'hours': 0
        }
        write_excel('cards.xlsx', [new_card], append=True)
        
        p = get_people_by_id(userid)
        str1 = '签退中'
        if p and p.get('ptype_id') == 1 and start > 9:
            allsalary = p.get('allsalary', 0) - 50
            update_people(userid, {'allsalary': allsalary})
            str1 = "迟到了，扣了50元"
        
        return render_to_response('qiantui.html', {'info': str1})

def qiantui(request):
    global userid
    over = int(time.strftime("%H"))
    date_str = time.strftime("%Y-%m-%d")
    
    cards = read_excel('cards.xlsx')
    card = None
    for c in cards:
        if c.get('cardid_id') == int(userid) and str(c.get('date')) == date_str:
            card = c
            break
    
    if card:
        card['over'] = over
        card['hours'] = card['over'] - card['start']
        hours = card['hours']
        write_excel('cards.xlsx', cards, append=False)
        
        p = get_people_by_id(userid)
        q = get_salary_type_by_id(p.get('ptype_id', 0))
        s = get_salary_by_peopleid(userid)
        
        if p.get('ptype_id') == 1:
            if hours > 8:
                new_allsalary = p.get('allsalary', 0) + (hours - 8) * 50
                update_people(userid, {'allsalary': new_allsalary})
            if over < 18:
                new_allsalary = p.get('allsalary', 0) - 50
                update_people(userid, {'allsalary': new_allsalary})
                update_salary(userid, {'forfeit': s.get('forfeit', 0) + 50})
        
        if p.get('ptype_id') == 2:
            new_allsalary = p.get('allsalary', 0) + hours * q.get('hour_pay', 0)
            update_people(userid, {'allsalary': new_allsalary})
        
        p = get_people_by_id(userid)
        update_salary(userid, {
            'hour': s.get('hour', 0) + hours,
            'sub': p.get('allsalary', 0)
        })
        
        str1 = "打卡完成！工作了" + str(hours) + "小时,加油哦！挣了" + str(p.get('allsalary', 0)) + "元"
        u = get_user_by_id(userid)
        return render_to_response('main.html', {'info': str1, 'users': u, 'people': p})
    else:
        u = get_user_by_id(userid)
        p = get_people_by_id(userid)
        return render_to_response('main.html', {'info': '请先签到！', 'users': u, 'people': p})

def daka(request):
    global userid
    today_str = datetime.datetime.now().strftime('%Y-%m-%d')
    cards = read_excel('cards.xlsx')
    
    card = None
    for c in cards:
        if c.get('cardid_id') == int(userid) and str(c.get('date')) == today_str:
            card = c
            break
    
    if card:
        if card.get('hours', 0) == 0:
            return render_to_response('qiantui.html', {'info': '请签退'})
        else:
            u = get_user_by_id(userid)
            p = get_people_by_id(userid)
            return render_to_response('main.html', {'info': "今天您已经打卡过了！", 'users': u, 'people': p})
    
    return render_to_response('qiandao.html', {'info': "打卡中！"})

def permiss_yewu(request):
    global userid
    yewu_list = read_excel('yewu.xlsx')
    
    if request.GET:
        yid = request.GET["id"]
        ispermiss = request.GET.get("is", False)
        
        yewu = None
        for y in yewu_list:
            if y.get('yewuid') == int(yid):
                yewu = y
                break
        
        if yewu:
            yewu['isover'] = True
            if ispermiss:
                yewu['ispermiss'] = True
                people = get_people_by_id(yewu.get('yewupeopleid_id'))
                if people and people.get('ptype_id') == 3:
                    salarytype = get_salary_type_by_id(people.get('ptype_id'))
                    new_allsalary = people.get('allsalary', 0) + salarytype.get('plus_pay', 0)
                    update_people(people.get('peopleid'), {'allsalary': new_allsalary})
                    
                    s = get_salary_by_peopleid(people.get('peopleid'))
                    update_salary(people.get('peopleid'), {
                        'plus': s.get('plus', 0) + salarytype.get('plus_pay', 0),
                        'sub': new_allsalary
                    })
            
            write_excel('yewu.xlsx', yewu_list, append=False)
    
    return render_to_response("permiss_yewu.html", {"yewu_list": yewu_list})

def pay(request):
    global userid
    salary_list = read_excel('salary.xlsx')
    people_list = read_excel('people.xlsx')
    
    for s in salary_list:
        for p in people_list:
            if p.get('peopleid') == s.get('salaryid_id'):
                s['sub'] = p.get('allsalary', 0)
                break
    write_excel('salary.xlsx', salary_list, append=False)
    
    if 'search_salary' in request.POST:
        search_id = request.POST['search_salary']
        try:
            search_id_int = int(search_id)
            s = get_salary_by_peopleid(search_id_int)
            p = get_people_by_id(search_id_int)
            if s and p:
                return render_to_response('show_salary.html', {"salary": s, "people": p})
        except:
            pass
    
    return render_to_response("pay.html", {"salary_list": salary_list, "people_list": people_list})

def print_pay(request):
    salary_list = read_excel('salary.xlsx')
    people_list = read_excel('people.xlsx')
    
    if request.GET:
        pid = request.GET["id"]
        try:
            pid_int = int(pid)
            s = get_salary_by_peopleid(pid_int)
            p = get_people_by_id(pid_int)
            
            if s and p:
                import codecs
                f = codecs.open('1.csv', 'a', "UTF-8")
                swriter = csv.writer(f, dialect='excel')
                swriter.writerow([s.get('salaryid_id'), p.get('name'), s.get('hour'), s.get('plus'), s.get('forfeit'), s.get('sub')])
                f.close()
                
                update_people(pid_int, {'allsalary': 0})
                update_salary(pid_int, {'sub': 0})
        except:
            pass
    
    return render_to_response("pay.html", {"salary_list": salary_list, "people_list": people_list})

def inset_people(request):
    global userid
    if request.POST:
        post = request.POST
        pid = post["id"]
        
        try:
            pid_int = int(pid)
        except:
            return render_to_response("insert_people.html")
        
        salary_types = read_excel('salary_types.xlsx')
        ptype_id = 0
        base_pay = 0
        for st in salary_types:
            if st.get('typename') == post["post_name"]:
                ptype_id = st.get('salary_typeid')
                base_pay = st.get('base_pay', 0)
                break
        
        new_salary = {
            'salaryid_id': pid_int,
            'hour': 0,
            'plus': 0,
            'forfeit': 0,
            'sub': 0
        }
        write_excel('salary.xlsx', [new_salary], append=True)
        
        new_people = {
            'peopleid': pid_int,
            'name': post["name"],
            'nation': post["nation"],
            'phone': post["phone"],
            'email': post["email"],
            'date': post["date"],
            'address': post["address"],
            'birthday': post["birthday"],
            'ptype_id': ptype_id,
            'allsalary': base_pay,
            'dept_id': 1,
            'sex': True if post["sex"] == "M" else False
        }
        write_excel('people.xlsx', [new_people], append=True)
    
    return render_to_response("insert_people.html")

def insert_yewu(request):
    global userid
    if request.POST:
        post = request.POST
        new_yewu = {
            'yewupeopleid_id': int(userid),
            'yewuid': int(post["id"]),
            'title': post["title"],
            'money': float(post["money"]),
            'person': post["person"],
            'date': post["date"],
            'beizhu': post["beizhu"],
            'ispermiss': False,
            'isover': False
        }
        write_excel('yewu.xlsx', [new_yewu], append=True)
    return render_to_response("insert_yewu.html")

def delete(request):
    global userid
    getid = request.GET["id"]
    people = read_excel('people.xlsx')
    people = [p for p in people if p.get('peopleid') != int(getid)]
    write_excel('people.xlsx', people, append=False)
    return render_to_response("delete.html")

def update_search(request):
    global userid
    return render_to_response('update_search.html')

def update_people(request):
    global userid
    if request.GET:
        pid = request.GET["id"]
        try:
            pid_int = int(pid)
        except:
            return render_to_response('main.html')
        
        people = get_people_by_id(pid_int)
        postss = get_salary_type_by_id(people.get('ptype_id', 0))
        
        if request.POST:
            post = request.POST
            updates = {}
            
            if post.get("nation", "") != "":
                updates['nation'] = post["nation"]
            if post.get("phone", "") != "":
                updates['phone'] = post["phone"]
            if post.get("email", "") != "":
                updates['email'] = post["email"]
            if post.get("date", "") != "":
                updates['date'] = post["date"]
            if post.get("address", "") != "":
                updates['address'] = post["address"]
            if post.get("post_name", "") != "":
                salary_types = read_excel('salary_types.xlsx')
                for st in salary_types:
                    if st.get('typename') == post["post_name"]:
                        updates['ptype_id'] = st.get('salary_typeid')
                        break
            if post.get("birthday", "") != "":
                updates['birthday'] = post["birthday"]
            
            update_people(pid_int, updates)
            
            u = get_user_by_id(userid)
            p = get_people_by_id(userid)
            return render_to_response('main.html', {'users': u, 'people': p})
        
        return render_to_response('update_people.html', {'people': people, 'post': postss})
    
    return render_to_response('main.html')

def browse_ever_yewu(request):
    global userid
    yewu_list = read_excel('yewu.xlsx')
    
    if 'search_yewu' in request.POST:
        search_id = request.POST['search_yewu']
        try:
            search_id_int = int(search_id)
            for y in yewu_list:
                if y.get('yewuid') == search_id_int:
                    return render_to_response('show_yewu.html', {"yewu": y})
        except:
            pass
    
    return render_to_response("show_ever_yewu.html", {"yewu_list": yewu_list})

def browse_ever_salary(request):
    global userid
    salary_list = read_excel('salary.xlsx')
    people_list = read_excel('people.xlsx')
    
    for s in salary_list:
        for p in people_list:
            if p.get('peopleid') == s.get('salaryid_id'):
                s['sub'] = p.get('allsalary', 0)
                break
    write_excel('salary.xlsx', salary_list, append=False)
    
    if 'search_salary' in request.POST:
        search_id = request.POST['search_salary']
        try:
            search_id_int = int(search_id)
            s = get_salary_by_peopleid(search_id_int)
            p = get_people_by_id(search_id_int)
            if s and p:
                return render_to_response('show_salary.html', {"salary": s, "people": p})
        except:
            pass
    
    return render_to_response("show_ever_salary.html", {"salary_list": salary_list, "people_list": people_list})

def browse_ever_people(request):
    global userid
    people_list = read_excel('people.xlsx')
    
    if 'search_people' in request.POST:
        search_id = request.POST['search_people']
        try:
            search_id_int = int(search_id)
            p = get_people_by_id(search_id_int)
            if p:
                return render_to_response('show_people.html', {"people": p})
        except:
            pass
    
    return render_to_response("show_ever_people.html", {"people_list": people_list})

def browse_salary(request):
    global userid
    p = get_people_by_id(userid)
    s = get_salary_by_peopleid(userid)
    return render_to_response("show_salary.html", {"people": p, "salary": s})

def browse_people(request):
    global userid
    p = get_people_by_id(userid)
    return render_to_response("show_people.html", {"people": p})

def search_people(request):
    if 'search_people' in request.POST:
        search_id = request.POST['search_people']
        try:
            search_id_int = int(search_id)
            p = get_people_by_id(search_id_int)
            if p:
                return render_to_response('show_people.html', {"people": p})
        except:
            pass
    return render_to_response('show_ever_people.html', {"people_list": []})

def details_yewu(request):
    global userid
    if 'search_name' in request.GET:
        search_title = request.GET['search_name']
        yewu_list = read_excel('yewu.xlsx')
        for y in yewu_list:
            if y.get('title') == search_title:
                if y.get('yewupeopleid_id') == int(userid):
                    return render_to_response('YEWUfull.html', {'yewu': y})
                break
    
    yewu_list = read_excel('yewu.xlsx')
    return render_to_response('show_yewu.html', {"yewu_list": yewu_list})

def salary_trend(request):
    global userid
    from collections import defaultdict
    
    records = read_excel('salary_records.xlsx')
    user_records = [r for r in records if r.get('peopleid') == int(userid)]
    
    monthly_data = defaultdict(lambda: {'total': 0, 'count': 0})
    quarterly_data = defaultdict(lambda: {'total': 0, 'count': 0})
    yearly_data = defaultdict(lambda: {'total': 0, 'count': 0})
    
    for r in user_records:
        year = int(r.get('year', 0))
        month = int(r.get('month', 0))
        total = float(r.get('total_salary', 0))
        
        month_key = f"{year}-{month:02d}"
        monthly_data[month_key]['total'] += total
        monthly_data[month_key]['count'] += 1
        
        quarter = (month - 1) // 3 + 1
        quarter_key = f"{year}Q{quarter}"
        quarterly_data[quarter_key]['total'] += total
        quarterly_data[quarter_key]['count'] += 1
        
        year_key = str(year)
        yearly_data[year_key]['total'] += total
        yearly_data[year_key]['count'] += 1
    
    monthly_avg = {k: v['total'] / v['count'] for k, v in monthly_data.items()}
    quarterly_avg = {k: v['total'] / v['count'] for k, v in quarterly_data.items()}
    yearly_avg = {k: v['total'] / v['count'] for k, v in yearly_data.items()}
    
    monthly_labels = sorted(monthly_avg.keys())
    monthly_values = [monthly_avg[k] for k in monthly_labels]
    
    quarterly_labels = sorted(quarterly_avg.keys())
    quarterly_values = [quarterly_avg[k] for k in quarterly_labels]
    
    yearly_labels = sorted(yearly_avg.keys())
    yearly_values = [yearly_avg[k] for k in yearly_labels]
    
    p = get_people_by_id(userid)
    u = get_user_by_id(userid)
    
    return render_to_response('salary_trend.html', {
        'people': p,
        'users': u,
        'monthly_labels': json.dumps(monthly_labels),
        'monthly_values': json.dumps(monthly_values),
        'quarterly_labels': json.dumps(quarterly_labels),
        'quarterly_values': json.dumps(quarterly_values),
        'yearly_labels': json.dumps(yearly_labels),
        'yearly_values': json.dumps(yearly_values),
    })

def department_compare(request):
    global userid
    from collections import defaultdict
    
    people = read_excel('people.xlsx')
    salaries = read_excel('salary.xlsx')
    depts = read_excel('departments.xlsx')
    
    dept_names = {d.get('dept_id'): d.get('dept_name', '') for d in depts}
    
    dept_data = defaultdict(list)
    for p in people:
        dept_id = p.get('dept_id', 1)
        s = get_salary_by_peopleid(p.get('peopleid'))
        if s:
            dept_data[dept_id].append(float(s.get('sub', 0)))
    
    dept_stats = []
    labels = []
    avg_salaries = []
    max_salaries = []
    min_salaries = []
    
    for dept_id, salaries_list in dept_data.items():
        if salaries_list:
            avg_sal = sum(salaries_list) / len(salaries_list)
            max_sal = max(salaries_list)
            min_sal = min(salaries_list)
            dept_name = dept_names.get(dept_id, f"部门{dept_id}")
            
            dept_stats.append({
                'dept_name': dept_name,
                'avg_salary': round(avg_sal, 2),
                'max_salary': round(max_sal, 2),
                'min_salary': round(min_sal, 2),
                'employee_count': len(salaries_list)
            })
            
            labels.append(dept_name)
            avg_salaries.append(round(avg_sal, 2))
            max_salaries.append(round(max_sal, 2))
            min_salaries.append(round(min_sal, 2))
    
    p = get_people_by_id(userid)
    u = get_user_by_id(userid)
    
    return render_to_response('department_compare.html', {
        'people': p,
        'users': u,
        'dept_stats': dept_stats,
        'labels': json.dumps(labels),
        'avg_salaries': json.dumps(avg_salaries),
        'max_salaries': json.dumps(max_salaries),
        'min_salaries': json.dumps(min_salaries),
    })

def performance_analysis(request):
    global userid
    from collections import defaultdict
    
    people = read_excel('people.xlsx')
    yewu = read_excel('yewu.xlsx')
    
    employee_rankings = defaultdict(lambda: {'count': 0, 'total_money': 0, 'commission': 0})
    
    for y in yewu:
        if y.get('ispermiss', False):
            pid = y.get('yewupeopleid_id')
            money = float(y.get('money', 0))
            employee_rankings[pid]['count'] += 1
            employee_rankings[pid]['total_money'] += money
            employee_rankings[pid]['commission'] += money * 0.05
    
    ranking_list = []
    for pid, stats in employee_rankings.items():
        p = get_people_by_id(pid)
        if p:
            ranking_list.append({
                'name': p.get('name', ''),
                'peopleid': pid,
                'business_count': stats['count'],
                'total_money': round(stats['total_money'], 2),
                'commission': round(stats['commission'], 2)
            })
    
    ranking_list.sort(key=lambda x: x['total_money'], reverse=True)
    
    monthly_trend = defaultdict(lambda: {'count': 0, 'money': 0})
    for y in yewu:
        if y.get('ispermiss', False):
            date_val = y.get('date')
            if date_val:
                if hasattr(date_val, 'strftime'):
                    month_key = date_val.strftime('%Y-%m')
                else:
                    try:
                        if isinstance(date_val, (str, unicode)):
                            dt = datetime.datetime.strptime(str(date_val), '%Y-%m-%d')
                            month_key = dt.strftime('%Y-%m')
                        else:
                            continue
                    except:
                        continue
                
                monthly_trend[month_key]['count'] += 1
                monthly_trend[month_key]['money'] += float(y.get('money', 0))
    
    monthly_labels = sorted(monthly_trend.keys())
    monthly_counts = [monthly_trend[k]['count'] for k in monthly_labels]
    monthly_money = [round(monthly_trend[k]['money'], 2) for k in monthly_labels]
    
    quarterly_trend = defaultdict(lambda: {'count': 0, 'money': 0})
    for month_key in monthly_labels:
        year, month = map(int, month_key.split('-'))
        quarter = (month - 1) // 3 + 1
        quarter_key = f"{year}Q{quarter}"
        quarterly_trend[quarter_key]['count'] += monthly_trend[month_key]['count']
        quarterly_trend[quarter_key]['money'] += monthly_trend[month_key]['money']
    
    quarterly_labels = sorted(quarterly_trend.keys())
    quarterly_counts = [quarterly_trend[k]['count'] for k in quarterly_labels]
    quarterly_money = [round(quarterly_trend[k]['money'], 2) for k in quarterly_labels]
    
    p = get_people_by_id(userid)
    u = get_user_by_id(userid)
    
    return render_to_response('performance_analysis.html', {
        'people': p,
        'users': u,
        'ranking_list': ranking_list,
        'monthly_labels': json.dumps(monthly_labels),
        'monthly_counts': json.dumps(monthly_counts),
        'monthly_money': json.dumps(monthly_money),
        'quarterly_labels': json.dumps(quarterly_labels),
        'quarterly_counts': json.dumps(quarterly_counts),
        'quarterly_money': json.dumps(quarterly_money),
    })

def comprehensive_report(request):
    global userid
    from collections import defaultdict
    
    people = read_excel('people.xlsx')
    salaries = read_excel('salary.xlsx')
    records = read_excel('salary_records.xlsx')
    yewu = read_excel('yewu.xlsx')
    
    total_employees = len(people)
    total_salary = sum(float(s.get('sub', 0)) for s in salaries)
    avg_salary = total_salary / total_employees if total_employees > 0 else 0
    
    monthly_cost = defaultdict(float)
    for r in records:
        year = r.get('year')
        month = r.get('month')
        if year and month:
            key = f"{year}-{int(month):02d}"
            monthly_cost[key] += float(r.get('total_salary', 0))
    
    cost_labels = sorted(monthly_cost.keys())
    cost_values = [round(monthly_cost[k], 2) for k in cost_labels]
    
    approved_yewu = [y for y in yewu if y.get('ispermiss', False)]
    total_business = sum(float(y.get('money', 0)) for y in approved_yewu)
    
    business_by_employee = defaultdict(float)
    for y in approved_yewu:
        pid = y.get('yewupeopleid_id')
        business_by_employee[pid] += float(y.get('money', 0))
    
    avg_business_per_employee = total_business / total_employees if total_employees > 0 else 0
    
    avg_output = {
        'avg_salary': round(avg_salary, 2),
        'avg_business': round(avg_business_per_employee, 2),
        'total_employees': total_employees,
        'total_salary': round(total_salary, 2),
        'total_business': round(total_business, 2),
    }
    
    dept_ids = list(set(p.get('dept_id', 1) for p in people))
    dept_labels = []
    dept_employee_count = []
    dept_avg_salary = []
    
    depts = read_excel('departments.xlsx')
    dept_names = {d.get('dept_id'): d.get('dept_name', '') for d in depts}
    
    for dept_id in sorted(dept_ids):
        dept_people = [p for p in people if p.get('dept_id') == dept_id]
        dept_salaries = []
        for p in dept_people:
            s = get_salary_by_peopleid(p.get('peopleid'))
            if s:
                dept_salaries.append(float(s.get('sub', 0)))
        
        dept_labels.append(dept_names.get(dept_id, f"部门{dept_id}"))
        dept_employee_count.append(len(dept_people))
        dept_avg_salary.append(round(sum(dept_salaries) / len(dept_salaries) if dept_salaries else 0, 2))
    
    p = get_people_by_id(userid)
    u = get_user_by_id(userid)
    
    return render_to_response('comprehensive_report.html', {
        'people': p,
        'users': u,
        'avg_output': avg_output,
        'cost_labels': json.dumps(cost_labels),
        'cost_values': json.dumps(cost_values),
        'dept_labels': json.dumps(dept_labels),
        'dept_employee_count': json.dumps(dept_employee_count),
        'dept_avg_salary': json.dumps(dept_avg_salary),
    })
