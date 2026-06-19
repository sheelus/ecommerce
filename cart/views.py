from django.shortcuts import render,redirect
from django.views import View
import razorpay
from cart.models import Cart,Order,Order_items
from shop.models import Product
from cart.forms import Checkoutform
import uuid
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator

@method_decorator(login_required,name='dispatch')
class Addtocart(View):
    def get(self,request,i):
        u=request.user
        p=Product.objects.get(id=i)

        try:
            c=Cart.objects.get(user=u,product=p)
            c.quantity=c.quantity+1
            c.save()
        except:
            c=Cart.objects.create(user=u,product=p,quantity=1)
            c.save()

        return redirect('cart:cartview')

class Decrementcart(View):
    def get(self, request, i):
        u = request.user
        c = Cart.objects.get(id=i)
        if(c.quantity>1):
           c.quantity = c.quantity - 1
           c.save()
        else:
            c.delete()

        return redirect('cart:cartview')

class Cartdelete(View):
    def get(self, request, i):
        u = request.user
        c = Cart.objects.get(id=i)
        c.delete()
        return redirect('cart:cartview')

@method_decorator(login_required,name='dispatch')
class CartView(View):
    def get(self,request):
        c=Cart.objects.filter(user=request.user)
        total=0
        for i in c:
            total+=i.subtotal()
        context = {'cart': c, 'total': total}
        return render(request,'cart.html',context)


@method_decorator(login_required,name='dispatch')
class CheckOut(View):
    def post(self,request):
        form_instance=Checkoutform(request.POST)
        if form_instance.is_valid():
            o=form=form_instance.save(commit=False)
            #user
            u=request.user
            o.user=u

            #amount
            c=Cart.objects.filter(user=u)
            total=0
            for i in c:
                total+=i.subtotal()
            o.amount=total
            o.save()

            if(o.payment_method=="Online"):
                #razorpay client connection
                client=razorpay.Client(auth=('rzp_test_T1ojEw3vEgLKQs','zNW6GpRXiUh4Hj5L8p90mwHQ'))
                print(client)

                #create an order using client
                response_payment=client.order.create(dict(amount=total*100,currency="INR"))
                print(response_payment)

                o.order_id=response_payment['id']
                o.save()
                context = {'payment': response_payment}
                return render(request, 'payment.html', context)
            else:
                id='ord_cod'+uuid.uuid4().hex[:12]
                o.order_id=id
                o.is_ordered = True
                o.save()
                c = Cart.objects.filter(user=request.user)
                for i in c:
                    item = Order_items.objects.create(order=o, product=i.product, quantity=i.quantity)
                    item.save()
                    item.product.stock = item.quantity
                    item.product.save()

                    c.delete()
                    return render(request, 'payment.html')


            #order_id

    def get(self,request):
        form_instance=Checkoutform()
        context={'form':form_instance}
        return render(request,'checkout.html',context)

from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
@method_decorator(login_required,name='dispatch')
@method_decorator(csrf_exempt,name='dispatch')
class Paymentsuccess(View):
    def post(self,request):
        id=request.POST.get('razorpay_order_id')

        #order
        o=Order.objects.get(order_id=id)
        o.is_ordered = True
        o.save()

        #order_items
        c=Cart.objects.filter(user=request.user)
        for i in c:
            item=Order_items.objects.create(order=o,product=i,quantity=i.quantity)
            item.save()
            item.product.stock=item.quantity
            item.product.save()

            c.delete()

        return render(request,'paymentsuccess.html')
@method_decorator(login_required,name='dispatch')
class Ordersummary(View):
    def get(self,request):
        o=Order.objects.filter(user=request.user,is_ordered=True)
        context={'order':o}
        return render(request,'ordersummary.html',context)



