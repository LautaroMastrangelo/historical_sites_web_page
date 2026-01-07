from tabnanny import check
from flask import Blueprint, render_template, flash, redirect, request
from src.core import board
from src.web.handlers.auth import check
from src.core.board.review import ReviewStatus
from src.core.services.verification_service import ReviewVerificationService
from src.core.services.review_service import ReviewSearchService

reviews = Blueprint("reviews", __name__)

@reviews.route("/reseña/<int:review_id>")
def review_detail(review_id):
    review = board.get_review_by_id(review_id)
    
    if not review:
        flash("Reseña no encontrada.", "error")
        return redirect("/moderacion_Reseñas")
    
    return render_template("review_detail.html", review=review)

@check("editor")
@reviews.route("/moderacion_Reseñas")
def review_moderation():
    filter_params = ReviewVerificationService.validate_review_filters(request.args)
    
    search_service = ReviewSearchService()
    filtered_reviews, total = search_service.search(**filter_params)

    return render_template("review_moderation.html", reviews=filtered_reviews, total=total)

@check("editor")
@reviews.route("/aprobar_reseña/<int:review_id>")
def aprove_review(review_id):
    review = board.get_review_by_id(review_id)
    
    if not _valid_review(review):
        return redirect("/moderacion_Reseñas")

    board.change_review_status(review, ReviewStatus.APROBADA)
    flash("Reseña aprobada exitosamente.", "success")
    return redirect("/moderacion_Reseñas")

@check("editor")
@reviews.route("/eliminar_reseña/<int:review_id>")
def delete_review(review_id):
    try:
        review = board.get_review_by_id(review_id)
        
        if not _valid_review(review):
            return redirect("/moderacion_Reseñas")
            
        board.eliminate_review(review_id)
        flash("Reseña eliminada exitosamente.", "success")
 
    except ValueError as e:
        flash(str(e), "error")
    except Exception as e:
        flash(f"Error inesperado: {str(e)}", "error")
        
    return redirect("/moderacion_Reseñas")

@check("editor")
@reviews.route("/rechazar_reseña/<int:review_id>", methods=["POST"])
def reject_review(review_id):
    from flask import request
    
    review = board.get_review_by_id(review_id)
    reject_reason = request.form.get('reject_reason', '').strip()
    
    if not _valid_review(review, reject_reason):
        return redirect("/moderacion_Reseñas")
    
    reject_message_invalid = ReviewVerificationService.validate_reject_message(reject_reason)
    if reject_message_invalid:
        flash(reject_message_invalid, "error")
        return redirect("/moderacion_Reseñas")

    board.reject_review(review, reject_reason)
    flash("Reseña rechazada exitosamente.", "success")
    return redirect("/moderacion_Reseñas")


def _valid_review(review, reject_reason=None):
    """
    valida que una review sea valida, retorna booleano.
    """
    data = {
        'rating': review.rating,
        'content': review.content,
        'status': review.status.value,
    }
    errors = ReviewVerificationService.validate_review_data(data)
    if errors:
        for error in errors:
            flash(error, "error")
        return False
    return True