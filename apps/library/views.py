from django.db.models import Count, Q
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    TemplateView,
    UpdateView,
)

from .forms import AuthorForm, BookForm
from .models import Author, Book


class BookListView(LoginRequiredMixin, ListView):
    """List all books."""

    queryset = Book.objects.prefetch_related('authors')
    ordering = ['title']
    template_name = 'library/book_list.html'
    context_object_name = 'books'
    paginate_by = 10

    def get_search_query(self):
        return self.request.GET.get('q', '').strip()

    def get_queryset(self):
        """Filter by title or author name when there is a search (?q=)."""
        queryset = super().get_queryset()
        query = self.get_search_query()
        if query:
            # distinct(): a book whose two authors both match shows up once.
            queryset = queryset.filter(
                Q(title__icontains=query) | Q(authors__name__icontains=query)
            ).distinct()
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['q'] = self.get_search_query()
        return context


class BookDetailView(LoginRequiredMixin, DetailView):
    """Display the details of a specific book."""

    queryset = Book.objects.prefetch_related('authors', 'category')
    template_name = 'library/book_detail.html'
    context_object_name = 'book'


class OwnerRequiredMixin(UserPassesTestMixin):
    """Only the user who registered the book may go on; others get 403.

    Put it after LoginRequiredMixin, so visitors are sent to the login page
    instead of seeing "forbidden".
    """

    def test_func(self):
        return self.get_object().registered_by == self.request.user


class BookCreateView(LoginRequiredMixin, CreateView):
    """Create a new book (and, on the fly, new authors/categories)."""

    model = Book
    form_class = BookForm
    template_name = 'library/book_form.html'
    # success_url: defaults to Book.get_absolute_url()

    def form_valid(self, form):
        # The registrant is never a form field: it is always whoever is logged in.
        form.instance.registered_by = self.request.user
        return super().form_valid(form)


class BookUpdateView(LoginRequiredMixin, OwnerRequiredMixin, UpdateView):
    """Update an existing book."""

    model = Book
    form_class = BookForm
    template_name = 'library/book_form.html'
    # success_url: defaults to Book.get_absolute_url()


class BookDeleteView(LoginRequiredMixin, OwnerRequiredMixin, DeleteView):
    """Ask for confirmation, then delete a book."""

    model = Book
    template_name = 'library/book_confirm_delete.html'
    context_object_name = 'book'
    success_url = reverse_lazy('library:book-list')


class AboutView(LoginRequiredMixin, TemplateView):
    """About page, with the total of books and how many are available."""

    template_name = 'library/about.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # One query that counts both numbers.
        context.update(
            Book.objects.aggregate(
                total_books=Count('pk'),
                available_books=Count('pk', filter=Q(is_available=True)),
            )
        )
        return context


class AuthorDetailView(LoginRequiredMixin, DetailView):
    """Display the details of a specific author."""

    model = Author
    template_name = 'library/author_detail.html'
    context_object_name = 'author'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['books'] = self.object.books.prefetch_related('category')
        return context


class AuthorCreateView(LoginRequiredMixin, CreateView):
    """Create a new author."""

    model = Author
    form_class = AuthorForm
    template_name = 'library/author_form.html'

    def form_valid(self, form):
        author = form.save()
        return redirect('library:author-detail', slug=author.slug)