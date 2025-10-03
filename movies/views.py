from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from .models import Movie, Review, Petition, PetitionVote


def index(request):
    search_term = request.GET.get('search')
    if search_term:
        movies = Movie.objects.filter(name__icontains=search_term)
    else:
        movies = Movie.objects.all()

    template_data = {}
    template_data['title'] = 'Movies'
    template_data['movies'] = movies
    return render(request, 'movies/index.html', {'template_data': template_data})


def show(request, id):
    movie = Movie.objects.get(id=id)
    reviews = Review.objects.filter(movie=movie)

    template_data = {}
    template_data['title'] = movie.name
    template_data['movie'] = movie
    template_data['reviews'] = reviews
    return render(request, 'movies/show.html', {'template_data': template_data})


@login_required
def create_review(request, id):
    if request.method == 'POST' and request.POST['comment'] != '':
        movie = Movie.objects.get(id=id)
        review = Review()
        review.comment = request.POST['comment']
        review.movie = movie
        review.user = request.user
        review.save()
        return redirect('movies.show', id=id)
    else:
        return redirect('movies.show', id=id)


@login_required
def edit_review(request, id, review_id):
    review = get_object_or_404(Review, id=review_id)
    if request.user != review.user:
        return redirect('movies.show', id=id)

    if request.method == 'GET':
        template_data = {}
        template_data['title'] = 'Edit Review'
        template_data['review'] = review
        return render(request, 'movies/edit_review.html', {'template_data': template_data})
    elif request.method == 'POST' and request.POST['comment'] != '':
        review = Review.objects.get(id=review_id)
        review.comment = request.POST['comment']
        review.save()
        return redirect('movies.show', id=id)
    else:
        return redirect('movies.show', id=id)


@login_required
def delete_review(request, id, review_id):
    review = get_object_or_404(Review, id=review_id, user=request.user)
    review.delete()
    return redirect('movies.show', id=id)


def petitions(request):
    petitions_list = Petition.objects.all().select_related('created_by').prefetch_related('votes').order_by('-created_at')

    template_data = {}
    template_data['title'] = 'Movie Petitions'
    template_data['petitions'] = petitions_list

    if request.user.is_authenticated:
        voted_ids = PetitionVote.objects.filter(user=request.user).values_list('petition_id', flat=True)
        template_data['voted_petition_ids'] = list(voted_ids)
    else:
        template_data['voted_petition_ids'] = []

    return render(request, 'movies/petitions.html', {'template_data': template_data})


@login_required
def create_petition(request):
    if request.method != 'POST':
        return redirect('movies.petitions')

    movie_title = request.POST.get('movie_title', '').strip()
    description = request.POST.get('description', '').strip()

    if not movie_title:
        messages.error(request, 'Movie title is required to create a petition.')
        return redirect('movies.petitions')

    Petition.objects.create(
        movie_title=movie_title,
        description=description,
        created_by=request.user
    )
    messages.success(request, 'Petition created successfully.')
    return redirect('movies.petitions')


@login_required
def vote_petition(request, petition_id):
    if request.method != 'POST':
        return redirect('movies.petitions')

    petition = get_object_or_404(Petition, id=petition_id)
    _, created = PetitionVote.objects.get_or_create(petition=petition, user=request.user)

    if created:
        messages.success(request, 'Your vote has been recorded.')
    else:
        messages.info(request, 'You have already voted on this petition.')

    return redirect('movies.petitions')
