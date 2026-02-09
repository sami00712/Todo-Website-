// frontend/src/components/TaskItem.tsx
'use client';

import React, { useState, useEffect } from 'react';
import { Task, TaskUpdateRequest } from '../lib/types';
import apiService from '../services/api';

interface TaskItemProps {
  task: Task;
  onTaskUpdated: () => void;
  onTaskDeleted: () => void;
}

const TaskItem: React.FC<TaskItemProps> = ({ task, onTaskUpdated, onTaskDeleted }) => {
  // Validate task ID at component initialization
  useEffect(() => {
    if (!task || typeof task.id === 'undefined' || task.id === null || task.id <= 0) {
      console.error('Invalid task provided to TaskItem:', task);
    }
  }, [task]);

  // If task is invalid, don't render anything or render an error message
  if (!task || typeof task.id === 'undefined' || task.id === null || task.id <= 0) {
    return (
      <div className="p-4 m-2 bg-red-100 border border-red-300 rounded text-red-700">
        Error: Invalid task data - cannot display task
      </div>
    );
  }

  const [isEditing, setIsEditing] = useState(false);
  const [editData, setEditData] = useState({
    title: task.title || '',
    description: task.description || '',
    completed: task.completed || false
  });
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  // Validate task ID before performing operations
  const validateTaskId = (): boolean => {
    if (!task || typeof task.id === 'undefined' || task.id === null || task.id <= 0) {
      setError('Invalid task: missing or invalid ID');
      console.error('Task validation failed:', task);
      return false;
    }
    return true;
  };

  const handleToggleComplete = async () => {
    if (!validateTaskId()) return;

    try {
      setLoading(true);
      // Send the complete task data to ensure all required fields are present
      await apiService.updateTask(task.id, {
        title: task.title,  // Include the existing title
        description: task.description,  // Include the existing description
        completed: !task.completed  // Toggle the completion status
      });
      onTaskUpdated();
    } catch (err: any) {
      setError(err.message || 'Failed to update task');
    } finally {
      setLoading(false);
    }
  };

  const handleEdit = async () => {
    if (!validateTaskId()) return;

    try {
      setLoading(true);
      // Ensure we always send all required fields
      await apiService.updateTask(task.id, {
        title: editData.title || task.title,  // Use new value or fallback to original
        description: editData.description !== undefined ? editData.description : task.description,  // Use new value or fallback to original
        completed: editData.completed !== undefined ? editData.completed : task.completed  // Use new value or fallback to original
      });
      setIsEditing(false);
      onTaskUpdated();
    } catch (err: any) {
      setError(err.message || 'Failed to update task');
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async () => {
    if (!validateTaskId()) return;

    if (window.confirm('Are you sure you want to delete this task?')) {
      try {
        setLoading(true);
        await apiService.deleteTask(task.id);
        onTaskDeleted();
      } catch (err: any) {
        setError(err.message || 'Failed to delete task');
      } finally {
        setLoading(false);
      }
    }
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
    const { name, value, type } = e.target;
    const val = type === 'checkbox' ? (e.target as HTMLInputElement).checked : value;
    setEditData(prev => ({
      ...prev,
      [name]: val
    }));
  };

  // First check if task is valid before rendering
  if (!task || typeof task.id === 'undefined' || task.id === null) {
    return (
      <div className="p-5 rounded-xl border bg-gray-100 dark:bg-gray-700/50 border-gray-200 dark:border-gray-600">
        <p className="text-gray-500 dark:text-gray-400">Invalid task data</p>
      </div>
    );
  }

  return (
    <div className={`p-5 rounded-xl border transition-all duration-300 ${
      task.completed
        ? 'bg-green-50/50 dark:bg-green-900/20 border-green-200 dark:border-green-800/50'
        : 'bg-white dark:bg-gray-800/50 border-gray-200 dark:border-gray-700 hover:border-primary-300 dark:hover:border-primary-500'
    } shadow-sm hover:shadow-md`}>
      {error && (
        <div className="mb-3 p-3 bg-red-100 dark:bg-red-900/30 text-red-700 dark:text-red-300 rounded-lg text-sm">
          {error}
        </div>
      )}

      {isEditing ? (
        <div className="space-y-4">
          <div className="space-y-3">
            <input
              type="text"
              name="title"
              value={editData.title}
              onChange={handleChange}
              className="w-full px-4 py-3 bg-gray-50 dark:bg-gray-700/50 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all"
              required
              placeholder="Task title..."
            />
            <textarea
              name="description"
              value={editData.description}
              onChange={handleChange}
              className="w-full px-4 py-3 bg-gray-50 dark:bg-gray-700/50 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all"
              rows={2}
              placeholder="Description (optional)"
            />
          </div>

          <div className="flex items-center">
            <label className="flex items-center cursor-pointer group">
              <input
                type="checkbox"
                name="completed"
                checked={editData.completed}
                onChange={handleChange}
                className="sr-only" // Hide default checkbox
              />
              <div className={`relative w-10 h-6 flex items-center transition-colors ${
                editData.completed ? 'bg-primary-600' : 'bg-gray-300 dark:bg-gray-600'
              } rounded-full p-1`}>
                <div className={`bg-white w-4 h-4 rounded-full shadow-md transform transition-transform ${
                  editData.completed ? 'translate-x-4' : ''
                }`}></div>
              </div>
              <span className="ml-3 text-sm font-medium text-gray-700 dark:text-gray-300 group-hover:text-primary-600 dark:group-hover:text-primary-400">
                Completed
              </span>
            </label>
          </div>

          <div className="flex space-x-3 pt-2">
            <button
              onClick={handleEdit}
              disabled={loading}
              className="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors duration-200 flex items-center"
            >
              {loading ? (
                <>
                  <svg className="animate-spin -ml-1 mr-2 h-4 w-4 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                  </svg>
                  Saving...
                </>
              ) : 'Save'}
            </button>
            <button
              onClick={() => setIsEditing(false)}
              className="px-4 py-2 bg-gray-500 text-white rounded-lg hover:bg-gray-600 transition-colors duration-200"
            >
              Cancel
            </button>
          </div>
        </div>
      ) : (
        <div className="flex items-start gap-4">
          <button
            onClick={handleToggleComplete}
            disabled={loading}
            className={`flex-shrink-0 mt-1 w-5 h-5 rounded border-2 flex items-center justify-center transition-colors ${
              task.completed
                ? 'bg-primary-600 border-primary-600 text-white'
                : 'border-gray-300 dark:border-gray-600 hover:border-primary-500'
            }`}
            aria-label={task.completed ? "Mark as incomplete" : "Mark as complete"}
          >
            {task.completed && (
              <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="3" d="M5 13l4 4L19 7"></path>
              </svg>
            )}
          </button>

          <div className="flex-1 min-w-0">
            <h3 className={`text-lg font-medium ${
              task.completed
                ? 'line-through text-gray-500 dark:text-gray-500'
                : 'text-gray-900 dark:text-white'
            }`}>
              {task.title}
            </h3>
            {task.description && (
              <p className={`mt-1 text-gray-600 dark:text-gray-400 ${
                task.completed ? 'line-through' : ''
              }`}>
                {task.description}
              </p>
            )}
            <div className="flex items-center gap-4 mt-3 text-xs text-gray-500 dark:text-gray-400">
              <span className="flex items-center">
                <svg className="w-3 h-3 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z"></path>
                </svg>
                {new Date(task.created_at).toLocaleDateString()}
              </span>
              {task.completed && (
                <span className="flex items-center">
                  <svg className="w-3 h-3 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"></path>
                  </svg>
                  Completed
                </span>
              )}
            </div>
          </div>

          <div className="flex flex-shrink-0 space-x-2">
            <button
              onClick={() => setIsEditing(true)}
              className="p-2 text-gray-500 hover:text-primary-600 dark:hover:text-primary-400 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors duration-200"
              disabled={loading}
              aria-label="Edit task"
            >
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z"></path>
              </svg>
            </button>
            <button
              onClick={handleDelete}
              className="p-2 text-gray-500 hover:text-red-600 dark:hover:text-red-400 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors duration-200"
              disabled={loading}
              aria-label="Delete task"
            >
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"></path>
              </svg>
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default TaskItem;