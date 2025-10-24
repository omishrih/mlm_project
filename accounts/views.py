import uuid
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.db import transaction
from .forms import RegistrationForm
from .models import User, Commission
from django.contrib.auth.decorators import login_required

PERCENTAGES = [25, 18, 12, 7, 3]

def make_referral_code():
    return "U" + uuid.uuid4().hex[:6].upper()

def generate_unique_referral_code():
    code = make_referral_code()
    while User.objects.filter(referral_code=code).exists():
        code = make_referral_code()
    return code

def creates_cycle(potential_referrer, new_user):
    current = potential_referrer
    steps = 0
    while current and steps < 100:
        if current == new_user:
            return True
        current = current.referrer
        steps += 1
    return False

def distribute_commission(new_user, amount):
    ref = new_user.referrer
    level = 1
    while ref and level <= 5:
        percent = PERCENTAGES[level - 1]
        commission_amount = (amount * Decimal(percent) / Decimal(100)).quantize(Decimal("0.01"))
        ref.wallet_balance = ref.wallet_balance + commission_amount
        ref.save(update_fields=["wallet_balance"])
        Commission.objects.create(user=ref, from_user=new_user, level=level, amount=commission_amount)
        ref = ref.referrer
        level += 1

@transaction.atomic
def register_view(request):
    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data["username"]
            password = form.cleaned_data["password1"]
            email = form.cleaned_data["email"]
            full_name = form.cleaned_data["full_name"]
            ref_code = form.cleaned_data.get("referral_code", "")  # form-only field, not model field
            tier = form.cleaned_data["tier"]

            user = User(username=username, email=email)
            user.set_password(password)
            user.first_name = full_name
            user.rank = 1 if tier == "1999" else (2 if tier == "2999" else 3)

            # generate a unique referral code for the new user
            user.referral_code = generate_unique_referral_code()

            # link referrer if referral code provided and valid
            if ref_code:
                try:
                    referrer = User.objects.get(referral_code=ref_code)
                except User.DoesNotExist:
                    referrer = None

                if referrer and referrer != user:
                    if not creates_cycle(referrer, user):
                        user.referrer = referrer

            user.save()

            amount = Decimal(tier)
            distribute_commission(new_user=user, amount=amount)

            login(request, user)
            return redirect("accounts:downline")
    else:
        form = RegistrationForm()
    return render(request, "accounts/registration.html", {"form": form})



@login_required
def downline_view(request, user_id=None):
    if user_id:
        current_user = get_object_or_404(User, pk=user_id)
    else:
        current_user = request.user

    tree = build_downline(current_user, depth=1, max_depth=3)
    return render(request, "accounts/downline.html", {"root": current_user, "tree": tree})

def build_downline(user, depth=1, max_depth=3):
    if depth > max_depth:
        return []
    nodes = []
  
    from .models import User  
    for u in User.objects.filter(referrer=user):
        nodes.append({
            "user": u,
            "level": depth,
            "children": build_downline(u, depth + 1, max_depth)
        })
    return nodes

@login_required
def dashboard(request):
    user = request.user  

    direct_referrals = User.objects.filter(referrer=user)

    wallet_balance = user.wallet_balance

    commissions = Commission.objects.filter(user=user).order_by('-id')[:10]

    context = {
        'user': user,
        'wallet_balance': wallet_balance,
        'direct_referrals': direct_referrals,
        'commissions': commissions,
    }

    return render(request, 'accounts/dashboard.html', context)