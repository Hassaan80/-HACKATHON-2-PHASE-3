'use client';

import { useEffect, useState, useCallback } from 'react';
import { useRouter } from 'next/navigation';
import { TaskList } from '@/components/tasks/TaskList';
import { Modal } from '@/components/ui/Modal';
import { TaskForm } from '@/components/tasks/TaskForm';
import { Container } from '@/components/layout/Container';
import { useTasks } from '@/hooks/useTasks';
import { useAuth } from '@/hooks/useAuth';
import { Task } from '@/lib/types';

export default function DashboardPage() {
  const router = useRouter();
  const { tasks, loading, error: tasksError, createTask, updateTask, toggleTask, deleteTask } = useTasks();
  const { isAuthenticated, isLoading: authLoading } = useAuth();

  // Create modal state
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [creating, setCreating] = useState(false);
  const [createError, setCreateError] = useState<string | null>(null);

  // Edit modal state
  const [showEditModal, setShowEditModal] = useState(false);
  const [editingTask, setEditingTask] = useState<Task | null>(null);
  const [editing, setEditing] = useState(false);
  const [editError, setEditError] = useState<string | null>(null);

  // Delete state
  const [showDeleteModal, setShowDeleteModal] = useState(false);
  const [taskToDeleteId, setTaskToDeleteId] = useState<string | null>(null);
  const [deleting, setDeleting] = useState(false);
  const [deleteError, setDeleteError] = useState<string | null>(null);

  // Redirect to signin if not authenticated
  useEffect(() => {
    if (!authLoading && isAuthenticated === false) {
      router.push('/signin');
    }
  }, [isAuthenticated, authLoading, router]);

  const handleToggleComplete = useCallback((id: string, completed: boolean) => {
    toggleTask(id, completed);
  }, [toggleTask]);

  const handleEdit = useCallback((task: Task) => {
    setEditingTask(task);
    setShowEditModal(true);
    setEditError(null);
  }, []);

  const handleDelete = useCallback((id: string) => {
    setTaskToDeleteId(id);
    setShowDeleteModal(true);
    setDeleteError(null);
  }, []);

  const handleCreateTask = useCallback(async (title: string, description: string) => {
    setCreating(true);
    setCreateError(null);
    try {
      await createTask(title, description);
      setShowCreateModal(false);
    } catch (err: any) {
      setCreateError(err?.error?.message || 'Failed to create task');
    } finally {
      setCreating(false);
    }
  }, [createTask]);

  const handleUpdateTask = useCallback(async (title: string, description: string) => {
    if (!editingTask) return;
    setEditing(true);
    setEditError(null);
    try {
      await updateTask(editingTask.id, { title, description });
      setShowEditModal(false);
      setEditingTask(null);
    } catch (err: any) {
      setEditError(err?.error?.message || 'Failed to update task');
    } finally {
      setEditing(false);
    }
  }, [editingTask, updateTask]);

  const handleConfirmDelete = useCallback(async () => {
    if (!taskToDeleteId) return;
    setDeleting(true);
    setDeleteError(null);
    try {
      await deleteTask(taskToDeleteId);
      setShowDeleteModal(false);
      setTaskToDeleteId(null);
    } catch (err: any) {
      setDeleteError(err?.error?.message || 'Failed to delete task');
    } finally {
      setDeleting(false);
    }
  }, [taskToDeleteId, deleteTask]);

  const handleCancelDelete = useCallback(() => {
    setShowDeleteModal(false);
    setTaskToDeleteId(null);
    setDeleteError(null);
  }, []);

  // Show loading state while checking auth
  if (authLoading) {
    return <div className="flex items-center justify-center min-h-screen">Loading...</div>;
  }

  return (
    <Container className="py-8">
      <TaskList
        tasks={tasks}
        loading={loading === 'idle' ? 'loading' : loading}
        error={tasksError}
        onToggleComplete={handleToggleComplete}
        onEdit={handleEdit}
        onDelete={handleDelete}
        onCreateTask={() => setShowCreateModal(true)}
      />

      {/* Create Task Modal */}
      <Modal
        isOpen={showCreateModal}
        onClose={() => {
          setShowCreateModal(false);
          setCreateError(null);
        }}
        title="Create New Task"
      >
        <TaskForm
          mode="create"
          onSave={handleCreateTask}
          onCancel={() => {
            setShowCreateModal(false);
            setCreateError(null);
          }}
          loading={creating}
          error={createError}
        />
      </Modal>

      {/* Edit Task Modal */}
      <Modal
        isOpen={showEditModal}
        onClose={() => {
          setShowEditModal(false);
          setEditingTask(null);
          setEditError(null);
        }}
        title="Edit Task"
      >
        <TaskForm
          mode="edit"
          task={editingTask || undefined}
          onSave={handleUpdateTask}
          onCancel={() => {
            setShowEditModal(false);
            setEditingTask(null);
            setEditError(null);
          }}
          loading={editing}
          error={editError}
        />
      </Modal>

      {/* Delete Confirmation Modal */}
      <Modal
        isOpen={showDeleteModal}
        onClose={handleCancelDelete}
        title="Delete Task"
      >
        <div className="space-y-4">
          <p className="text-gray-600">
            Are you sure you want to delete this task? This action cannot be undone.
          </p>
          {deleteError && (
            <p className="text-red-500 text-sm">{deleteError}</p>
          )}
          <div className="flex justify-end gap-3">
            <button
              onClick={handleCancelDelete}
              className="px-4 py-2 text-gray-600 hover:text-gray-800"
              disabled={deleting}
            >
              Cancel
            </button>
            <button
              onClick={handleConfirmDelete}
              className="px-4 py-2 bg-red-500 text-white rounded hover:bg-red-600 disabled:opacity-50"
              disabled={deleting}
            >
              {deleting ? 'Deleting...' : 'Delete'}
            </button>
          </div>
        </div>
      </Modal>
    </Container>
  );
}
