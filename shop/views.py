from django.shortcuts import render,redirect
from shop.models import Category
from django.views import View
from shop.forms import SignUpForm,LoginForm,ProductForm,CategoryForm,StockForm
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from shop.decorators import admin_required
from shop.models import Product
from django.contrib.auth import authenticate,login,logout
from django.contrib import messages


# Create your views here.
class Categories(View):
    def get(self, request):
        c = Category.objects.all()
        context = {'categories': c}
        return render(request,'categories.html',context)

class Products(View):
    def get(self, request,i):
        c=Category.objects.get(id=i)
        context={'category':c}
        return render(request,'products.html',context)

class Productdetail(View):
    def get(self, request,i):
        p=Product.objects.get(id=i)
        context = {'product':p}
        return render(request,'productdetail.html',context)

@method_decorator(admin_required,name='dispatch')
@method_decorator(login_required,name='dispatch')
class Addcategory(View):
    def get(self, request):
        form_instance = CategoryForm()
        context = {'form': form_instance}
        return render(request, 'addcategory.html',context)

    def post(self,request):
        form_instance=CategoryForm(request.POST,request.FILES)
        if form_instance.is_valid():
            form_instance.save()
            return redirect('categories')
@method_decorator(login_required,name='dispatch')
class Addproduct(View):
    def get(self, request):
        form_instance = ProductForm()
        context = {'form': form_instance}
        return render(request, 'addproduct.html',context)

    def post(self,request):
        form_instance=ProductForm(request.POST,request.FILES)
        if form_instance.is_valid():
            form_instance.save()
            return redirect('categories')
@method_decorator(login_required,name='dispatch')
class Addstock(View):
    def get(self, request,i):
        s=Product.objects.get(id=i)
        form_instance = StockForm(instance=s)
        context={'form':form_instance}
        return render(request, 'addstock.html',context)

    def post(self, request,i):
        s=Product.objects.get(id=i)
        form_instance = StockForm(request.POST,request.FILES,instance=s)
        if(form_instance.is_valid()):
            form_instance.save()
            return redirect('categories')

class Register(View):
    def post(self, request):
        form_instance = SignUpForm(request.POST)
        if form_instance.is_valid():
            form_instance.save()
            return redirect('shop:userlogin')

    def get(self, request):
        form_instance = SignUpForm()
        context = {'form': form_instance}
        return render(request, 'register.html', context)

class Userlogin(View):
    def get(self,request):
        form_instance=LoginForm()
        context={'form':form_instance}
        return render(request, 'login.html',context)

    def post(self,request):
        form_instance=LoginForm(request.POST)
        if form_instance.is_valid():
            data=form_instance.cleaned_data
            u=data['username']
            p=data['password']
            user=authenticate(username=u,password=p)
            if user:
                login(request,user)
                return redirect('categories')
            else:
                messages.error(request, "Invalid login details provided.")
                return redirect('shop:userlogin')
@method_decorator(login_required,name='dispatch')
class Userlogout(View):
    def get(self,request):
        logout(request)
        print(request.user)
        return redirect('shop:userlogin')

