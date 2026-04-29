# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import models

ROLE_CHOICES = (
    ('admin', '系统管理员'),
    ('finance', '财务人员'),
    ('manager', '部门经理'),
    ('employee', '普通员工'),
)

class Department(models.Model):
    deptid = models.IntegerField(primary_key=True, verbose_name='部门ID')
    deptname = models.CharField(max_length=50, verbose_name='部门名称')
    description = models.CharField(max_length=200, blank=True, null=True, verbose_name='部门描述')

    class Meta:
        verbose_name = '部门'
        verbose_name_plural = verbose_name

    def __unicode__(self):
        return self.deptname

    def __str__(self):
        return self.deptname

class Users(models.Model):
    userid = models.IntegerField(primary_key=True, verbose_name='用户ID')
    password = models.CharField(max_length=128, verbose_name='密码')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='employee', verbose_name='角色')

    class Meta:
        verbose_name = '用户'
        verbose_name_plural = verbose_name

    def __unicode__(self):
        return str(self.userid)

    def __str__(self):
        return str(self.userid)

    def is_admin(self):
        return self.role == 'admin'

    def is_finance(self):
        return self.role in ['admin', 'finance']

    def is_manager(self):
        return self.role in ['admin', 'finance', 'manager']

class Salary_type(models.Model):
    salary_typeid = models.IntegerField(primary_key=True, verbose_name='工资类型ID')
    typename = models.CharField(max_length=30, verbose_name='类型名称')
    hour_pay = models.FloatField(verbose_name='小时工资')
    plus_pay = models.FloatField(verbose_name='提成工资')
    base_pay = models.FloatField(verbose_name='基本工资')

    class Meta:
        verbose_name = '工资类型'
        verbose_name_plural = verbose_name

    def __unicode__(self):
        return self.typename

    def __str__(self):
        return self.typename

class People(models.Model):
    peopleid = models.IntegerField(primary_key=True, verbose_name='员工ID')
    name = models.CharField(max_length=30, verbose_name='姓名')
    nation = models.CharField(max_length=7, verbose_name='民族')
    sex = models.BooleanField(default=True, verbose_name='性别')
    phone = models.CharField(max_length=11, verbose_name='电话')
    email = models.EmailField(verbose_name='邮箱')
    address = models.CharField(max_length=50, verbose_name='地址')
    birthday = models.DateField(verbose_name='出生日期')
    date = models.DateField(verbose_name='入职日期')
    allsalary = models.FloatField(default=0, verbose_name='累计工资')
    ptype = models.ForeignKey(Salary_type, on_delete=models.PROTECT, verbose_name='工资类型')
    department = models.ForeignKey(Department, on_delete=models.PROTECT, null=True, blank=True, verbose_name='所属部门')

    class Meta:
        verbose_name = '员工'
        verbose_name_plural = verbose_name

    def __unicode__(self):
        return self.name

    def __str__(self):
        return self.name

class Salary(models.Model):
    salaryid = models.ForeignKey(People, primary_key=True, on_delete=models.CASCADE, verbose_name='员工')
    hour = models.FloatField(default=0, verbose_name='工作小时')
    plus = models.FloatField(default=0, verbose_name='提成')
    forfeit = models.FloatField(default=0, verbose_name='罚款')
    sub = models.FloatField(default=0, verbose_name='实发工资')

    class Meta:
        verbose_name = '工资'
        verbose_name_plural = verbose_name

    def __unicode__(self):
        return '{}的工资'.format(self.salaryid.name)

    def __str__(self):
        return '{}的工资'.format(self.salaryid.name)

class SalaryHistory(models.Model):
    id = models.AutoField(primary_key=True)
    people = models.ForeignKey(People, on_delete=models.CASCADE, verbose_name='员工')
    year = models.IntegerField(verbose_name='年份')
    month = models.IntegerField(verbose_name='月份')
    base_salary = models.FloatField(default=0, verbose_name='基本工资')
    hour_salary = models.FloatField(default=0, verbose_name='小时工资')
    bonus = models.FloatField(default=0, verbose_name='提成/奖金')
    forfeit = models.FloatField(default=0, verbose_name='罚款')
    total_salary = models.FloatField(default=0, verbose_name='总工资')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        verbose_name = '工资历史记录'
        verbose_name_plural = verbose_name
        unique_together = ('people', 'year', 'month')
        constraints = [
            models.UniqueConstraint(fields=['people', 'year', 'month'], name='unique_salary_history')
        ]

    def __unicode__(self):
        return '{} {}-{} 工资记录'.format(self.people.name, self.year, self.month)

    def __str__(self):
        return '{} {}-{} 工资记录'.format(self.people.name, self.year, self.month)

class Yewu(models.Model):
    yewuid = models.IntegerField(primary_key=True, verbose_name='业务ID')
    yewupeopleid = models.ForeignKey(Users, on_delete=models.PROTECT, verbose_name='业务负责人')
    title = models.CharField(max_length=50, verbose_name='业务名称')
    person = models.CharField(max_length=30, verbose_name='联系人')
    beizhu = models.CharField(max_length=100, blank=True, null=True, verbose_name='备注')
    date = models.DateField(verbose_name='业务日期')
    money = models.FloatField(verbose_name='业务金额')
    ispermiss = models.BooleanField(default=False, verbose_name='是否通过')
    isover = models.BooleanField(default=False, verbose_name='是否审核')

    class Meta:
        verbose_name = '业务记录'
        verbose_name_plural = verbose_name

    def __unicode__(self):
        return self.title

    def __str__(self):
        return self.title

class Card(models.Model):
    id = models.AutoField(primary_key=True)
    cardid = models.ForeignKey(People, on_delete=models.CASCADE, verbose_name='员工')
    start = models.IntegerField(verbose_name='上班时间')
    over = models.IntegerField(default=0, verbose_name='下班时间')
    date = models.DateField(verbose_name='日期')
    hours = models.IntegerField(default=0, verbose_name='工作小时数')

    class Meta:
        verbose_name = '打卡记录'
        verbose_name_plural = verbose_name
        unique_together = ('cardid', 'date')
        constraints = [
            models.UniqueConstraint(fields=['cardid', 'date'], name='unique_card_date')
        ]

    def __unicode__(self):
        return '{} {} 打卡记录'.format(self.cardid.name, self.date)

    def __str__(self):
        return '{} {} 打卡记录'.format(self.cardid.name, self.date)
