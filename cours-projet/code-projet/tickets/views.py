from django.shortcuts import render

# Create your views here.
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DetailView, ListView

from .forms import MessageForm, TicketForm
from .models import Ticket


class TicketQuerysetMixin:
    """Un agent voit tout ; un client voit seulement ses tickets."""

    def get_queryset(self):
        qs = Ticket.objects.select_related("author", "category")
        if self.request.user.is_agent:
            return qs
        return qs.filter(author=self.request.user)


class TicketListView(LoginRequiredMixin, TicketQuerysetMixin, ListView):
    template_name = "tickets/ticket_list.html"
    context_object_name = "tickets"
    paginate_by = 20


class TicketDetailView(LoginRequiredMixin, TicketQuerysetMixin, DetailView):
    template_name = "tickets/ticket_detail.html"
    context_object_name = "ticket"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["message_form"] = MessageForm()
        return context


class TicketCreateView(LoginRequiredMixin, CreateView):
    form_class = TicketForm
    template_name = "tickets/ticket_form.html"
    success_url = reverse_lazy("ticket_list")

    def get_initial(self):
        initial = super().get_initial()
        initial["title"] = self.request.GET.get("title", "")
        initial["description"] = self.request.GET.get("description", "")
        return initial

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)


@login_required
@require_POST
def add_message(request, pk):
    qs = Ticket.objects.all() if request.user.is_agent else Ticket.objects.filter(author=request.user)
    ticket = get_object_or_404(qs, pk=pk)
    form = MessageForm(request.POST)
    if form.is_valid():
        message = form.save(commit=False)
        message.ticket = ticket
        message.author = request.user
        message.save()
    return redirect("ticket_detail", pk=ticket.pk)


@login_required
@require_POST
def change_status(request, pk):
    if not request.user.is_agent:
        return HttpResponseForbidden("Réservé aux agents.")
    ticket = get_object_or_404(Ticket, pk=pk)
    new_status = request.POST.get("status")
    if new_status in Ticket.Status.values:
        ticket.status = new_status
        ticket.save(update_fields=["status", "updated_at"])
    return redirect("ticket_detail", pk=ticket.pk)