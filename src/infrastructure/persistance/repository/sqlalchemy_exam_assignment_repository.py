from typing import Optional, List

from src.domain.entity.exam_assignment import ExamAssignment, ExamAssignmentStatus
from src.domain.repository.exam_assignment_repository import ExamAssignmentRepository
from src.infrastructure.persistance.database import Database
from src.infrastructure.persistance.models import ExamAssignmentModel


class SQLAlchemyExamAssignmentRepository(ExamAssignmentRepository):
    def __init__(self, database: Database):
        self._database = database

    def find_all(self) -> List[ExamAssignment]:
        with self._database.session_scope() as session:
            models = session.query(ExamAssignmentModel).all()
            return [self._to_entity(model) for model in models]

    def find_by_id(self, id_: int) -> Optional[ExamAssignment]:
        with self._database.session_scope() as session:
            model = session.query(ExamAssignmentModel).filter(ExamAssignmentModel.id == id_).first()
            if model is None:
                return None
            return self._to_entity(model)

    def add(self, entity: ExamAssignment) -> ExamAssignment:
        with self._database.session_scope() as session:
            model = self._to_model(entity)
            session.add(model)
            session.flush()
            session.refresh(model)
            return self._to_entity(model)

    def update(self, entity: ExamAssignment) -> ExamAssignment:
        with self._database.session_scope() as session:
            model = session.query(ExamAssignmentModel).filter(ExamAssignmentModel.id == entity.id).first()
            if model is None:
                raise ValueError(f"ExamAssignment with id {entity.id} not found")
            model = self._to_model(entity, model)
            session.flush()
            session.refresh(model)
            return self._to_entity(model)

    def delete_by_id(self, id_: int):
        with self._database.session_scope() as session:
            model = session.query(ExamAssignmentModel).filter(ExamAssignmentModel.id == id_).first()
            if model is None:
                raise ValueError(f"ExamAssignment with id {id_} not found")
            session.delete(model)
            session.flush()

    def find_by_user_id(self, user_id: int) -> List[ExamAssignment]:
        with self._database.session_scope() as session:
            models = session.query(ExamAssignmentModel).filter(
                ExamAssignmentModel.assigned_to_user_id == user_id
            ).order_by(ExamAssignmentModel.assigned_at.desc()).all()
            return [self._to_entity(model) for model in models]

    def find_by_exam_variant_id(self, exam_variant_id: int) -> List[ExamAssignment]:
        with self._database.session_scope() as session:
            models = session.query(ExamAssignmentModel).filter(
                ExamAssignmentModel.exam_variant_id == exam_variant_id
            ).order_by(ExamAssignmentModel.assigned_at.desc()).all()
            return [self._to_entity(model) for model in models]

    def find_by_assigned_by_user_id(self, assigned_by_user_id: int) -> List[ExamAssignment]:
        with self._database.session_scope() as session:
            models = session.query(ExamAssignmentModel).filter(
                ExamAssignmentModel.assigned_by_user_id == assigned_by_user_id
            ).order_by(ExamAssignmentModel.assigned_at.desc()).all()
            return [self._to_entity(model) for model in models]

    def update_status(self, assignment_id: int, new_status: str) -> ExamAssignment:
        with self._database.session_scope() as session:
            model = session.query(ExamAssignmentModel).filter(ExamAssignmentModel.id == assignment_id).first()
            if model is None:
                raise ValueError(f"ExamAssignment with id {assignment_id} not found")
            model.status = new_status
            session.flush()
            session.refresh(model)
            return self._to_entity(model)

    @staticmethod
    def _to_entity(model: ExamAssignmentModel) -> ExamAssignment:
        return ExamAssignment(
            id=model.id,
            exam_variant_id=model.exam_variant_id,
            assigned_to_user_id=model.assigned_to_user_id,
            assigned_by_user_id=model.assigned_by_user_id,
            status=ExamAssignmentStatus(model.status),
            assigned_at=model.assigned_at,
            deadline=model.deadline,
            started_at=model.started_at,
            completed_at=model.completed_at,
            score=model.score,
            max_score=model.max_score
        )

    @staticmethod
    def _to_model(entity: ExamAssignment, model: Optional[ExamAssignmentModel] = None) -> ExamAssignmentModel:
        if model is None:
            model = ExamAssignmentModel()

        if hasattr(entity, 'id') and entity.id is not None:
            model.id = entity.id
        model.exam_variant_id = entity.exam_variant_id
        model.assigned_to_user_id = entity.assigned_to_user_id
        model.assigned_by_user_id = entity.assigned_by_user_id
        model.status = entity.status.value
        model.assigned_at = entity.assigned_at
        model.deadline = entity.deadline
        model.started_at = entity.started_at
        model.completed_at = entity.completed_at
        model.score = entity.score
        model.max_score = entity.max_score

        return model

