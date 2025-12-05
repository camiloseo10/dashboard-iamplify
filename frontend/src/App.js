import React, { useState, useEffect } from "react";
import "./App.css";
import { BrowserRouter, Routes, Route, NavLink } from "react-router-dom";
import axios from "axios";
import { 
  BarChart, 
  Users, 
  Clock, 
  TrendingUp, 
  Lightbulb, 
  Target,
  Calendar,
  PieChart as PieChartIcon,
  Activity,
  Award,
  Plus,
  ThumbsUp,
  AlertCircle
} from "lucide-react";
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
  ArcElement,
} from 'chart.js';
import { Bar, Pie } from 'react-chartjs-2';

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
  ArcElement
);

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Main Dashboard Component
const Dashboard = () => {
  const [companyHealth, setCompanyHealth] = useState(null);
  const [processOptimization, setProcessOptimization] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      const [healthResponse, optimizationResponse] = await Promise.all([
        axios.get(`${API}/dashboard/company-health`),
        axios.get(`${API}/dashboard/process-optimization`)
      ]);
      
      setCompanyHealth(healthResponse.data);
      setProcessOptimization(optimizationResponse.data);
      setLoading(false);
    } catch (error) {
      console.error('Error fetching dashboard data:', error);
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Cargando dashboard colaborativo...</p>
        </div>
      </div>
    );
  }

  // Preparar datos para gráficos
  const timeDistributionData = {
    labels: companyHealth?.time_distribution?.map(item => item._id) || [],
    datasets: [{
      label: 'Horas Totales',
      data: companyHealth?.time_distribution?.map(item => item.total_hours) || [],
      backgroundColor: ['#3B82F6', '#10B981', '#F59E0B', '#EF4444'],
      borderColor: ['#2563EB', '#059669', '#D97706', '#DC2626'],
      borderWidth: 1
    }]
  };

  const departmentData = {
    labels: companyHealth?.department_distribution?.map(item => item._id) || [],
    datasets: [{
      label: 'Distribución por Departamento',
      data: companyHealth?.department_distribution?.map(item => item.total_hours) || [],
      backgroundColor: [
        '#8B5CF6', '#06B6D4', '#84CC16', '#F97316', 
        '#EC4899', '#6366F1', '#14B8A6', '#EAB308'
      ]
    }]
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-6">
            <div className="flex items-center">
              <Activity className="h-8 w-8 text-blue-600 mr-3" />
              <div>
                <h1 className="text-2xl font-bold text-gray-900">Dashboard Colaborativo</h1>
                <p className="text-sm text-gray-600">Mejoremos juntos como empresa 🚀</p>
              </div>
            </div>
            <div className="flex items-center space-x-4">
              <div className="text-center">
                <div className="text-2xl font-bold text-blue-600">{companyHealth?.total_employees || 0}</div>
                <div className="text-xs text-gray-500">Colaboradores</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-green-600">{companyHealth?.pending_suggestions || 0}</div>
                <div className="text-xs text-gray-500">Sugerencias</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <div className="bg-white rounded-lg shadow-sm p-6">
            <div className="flex items-center">
              <div className="p-2 bg-blue-100 rounded">
                <Clock className="h-6 w-6 text-blue-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Distribución de Tiempo</p>
                <p className="text-2xl font-semibold text-gray-900">
                  {companyHealth?.time_distribution?.length || 0} tipos
                </p>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow-sm p-6">
            <div className="flex items-center">
              <div className="p-2 bg-green-100 rounded">
                <Users className="h-6 w-6 text-green-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Departamentos Activos</p>
                <p className="text-2xl font-semibold text-gray-900">
                  {companyHealth?.department_distribution?.length || 0}
                </p>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow-sm p-6">
            <div className="flex items-center">
              <div className="p-2 bg-yellow-100 rounded">
                <TrendingUp className="h-6 w-6 text-yellow-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Oportunidades</p>
                <p className="text-2xl font-semibold text-gray-900">
                  {processOptimization?.optimization_opportunities || 0}
                </p>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow-sm p-6">
            <div className="flex items-center">
              <div className="p-2 bg-purple-100 rounded">
                <Lightbulb className="h-6 w-6 text-purple-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Ideas Propuestas</p>
                <p className="text-2xl font-semibold text-gray-900">
                  {companyHealth?.total_suggestions || 0}
                </p>
              </div>
            </div>
          </div>
        </div>

        {/* Charts Section */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
          {/* Time Distribution Chart */}
          <div className="bg-white rounded-lg shadow-sm p-6">
            <div className="flex items-center mb-4">
              <BarChart className="h-5 w-5 text-blue-600 mr-2" />
              <h3 className="text-lg font-semibold text-gray-900">Distribución de Tiempo por Tipo</h3>
            </div>
            {companyHealth?.time_distribution?.length > 0 ? (
              <Bar 
                data={timeDistributionData} 
                options={{
                  responsive: true,
                  plugins: {
                    legend: { display: false },
                    tooltip: {
                      callbacks: {
                        label: (context) => `${context.parsed.y} horas`
                      }
                    }
                  },
                  scales: {
                    y: {
                      beginAtZero: true,
                      title: { display: true, text: 'Horas' }
                    }
                  }
                }}
              />
            ) : (
              <div className="text-center py-8 text-gray-500">
                No hay datos disponibles aún
              </div>
            )}
          </div>

          {/* Department Distribution */}
          <div className="bg-white rounded-lg shadow-sm p-6">
            <div className="flex items-center mb-4">
              <PieChartIcon className="h-5 w-5 text-green-600 mr-2" />
              <h3 className="text-lg font-semibold text-gray-900">Distribución por Departamento</h3>
            </div>
            {companyHealth?.department_distribution?.length > 0 ? (
              <Pie 
                data={departmentData}
                options={{
                  responsive: true,
                  plugins: {
                    legend: { position: 'bottom' },
                    tooltip: {
                      callbacks: {
                        label: (context) => `${context.label}: ${context.parsed} horas`
                      }
                    }
                  }
                }}
              />
            ) : (
              <div className="text-center py-8 text-gray-500">
                No hay datos disponibles aún
              </div>
            )}
          </div>
        </div>

        {/* Top Activities */}
        <div className="bg-white rounded-lg shadow-sm p-6 mb-8">
          <div className="flex items-center mb-4">
            <Target className="h-5 w-5 text-orange-600 mr-2" />
            <h3 className="text-lg font-semibold text-gray-900">Actividades con Mayor Dedicación</h3>
          </div>
          <div className="space-y-4">
            {companyHealth?.top_activities?.slice(0, 5).map((activity, index) => (
              <div key={activity._id} className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
                <div className="flex items-center">
                  <div className="w-8 h-8 bg-orange-100 rounded-full flex items-center justify-center mr-3">
                    <span className="text-sm font-semibold text-orange-600">#{index + 1}</span>
                  </div>
                  <div>
                    <p className="font-medium text-gray-900">{activity._id}</p>
                    <p className="text-sm text-gray-600">
                      Promedio: {activity.avg_hours?.toFixed(1)} horas por entrada
                    </p>
                  </div>
                </div>
                <div className="text-right">
                  <p className="text-lg font-semibold text-gray-900">
                    {activity.total_hours.toFixed(1)} h
                  </p>
                  <p className="text-sm text-gray-600">Total</p>
                </div>
              </div>
            )) || (
              <div className="text-center py-8 text-gray-500">
                No hay actividades registradas aún
              </div>
            )}
          </div>
        </div>

        {/* Process Optimization Opportunities */}
        {processOptimization?.inefficient_processes?.length > 0 && (
          <div className="bg-white rounded-lg shadow-sm p-6">
            <div className="flex items-center mb-4">
              <AlertCircle className="h-5 w-5 text-yellow-600 mr-2" />
              <h3 className="text-lg font-semibold text-gray-900">Oportunidades de Optimización</h3>
              <span className="ml-2 text-sm text-gray-600">(Procesos que toman más tiempo del estimado)</span>
            </div>
            <div className="space-y-3">
              {processOptimization.inefficient_processes.slice(0, 5).map((process) => (
                <div key={process._id} className="flex items-center justify-between p-4 bg-yellow-50 rounded-lg border border-yellow-200">
                  <div>
                    <p className="font-medium text-gray-900">{process._id}</p>
                    <p className="text-sm text-gray-600">{process.category}</p>
                  </div>
                  <div className="text-right">
                    <p className="text-sm font-medium text-yellow-700">
                      {((process.efficiency_ratio - 1) * 100).toFixed(0)}% más tiempo
                    </p>
                    <p className="text-xs text-gray-600">
                      {process.avg_actual_hours.toFixed(1)}h vs {process.estimated_hours}h estimado
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

// Time Entry Component
const TimeEntry = () => {
  const [employees, setEmployees] = useState([]);
  const [tasks, setTasks] = useState([]);
  const [formData, setFormData] = useState({
    employee_id: '',
    task_id: '',
    hours_spent: '',
    notes: '',
    client: '',
    project: ''
  });
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState(false);

  useEffect(() => {
    fetchEmployees();
    fetchTasks();
  }, []);

  const fetchEmployees = async () => {
    try {
      const response = await axios.get(`${API}/employees`);
      setEmployees(response.data);
    } catch (error) {
      console.error('Error fetching employees:', error);
    }
  };

  const fetchTasks = async () => {
    try {
      const response = await axios.get(`${API}/tasks`);
      setTasks(response.data);
    } catch (error) {
      console.error('Error fetching tasks:', error);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    
    try {
      await axios.post(`${API}/time-entries`, {
        ...formData,
        hours_spent: parseFloat(formData.hours_spent)
      });
      
      setSuccess(true);
      setFormData({
        employee_id: '',
        task_id: '',
        hours_spent: '',
        notes: '',
        client: '',
        project: ''
      });
      
      setTimeout(() => setSuccess(false), 3000);
    } catch (error) {
      console.error('Error creating time entry:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-2xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="bg-white rounded-lg shadow-sm p-6">
          <div className="flex items-center mb-6">
            <Clock className="h-6 w-6 text-blue-600 mr-3" />
            <h2 className="text-xl font-semibold text-gray-900">Registrar Tiempo de Trabajo</h2>
          </div>

          {success && (
            <div className="mb-6 p-4 bg-green-100 border border-green-400 text-green-700 rounded">
              ¡Tiempo registrado exitosamente! Gracias por contribuir a nuestros datos colaborativos.
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-6">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Empleado
              </label>
              <select
                value={formData.employee_id}
                onChange={(e) => setFormData({...formData, employee_id: e.target.value})}
                required
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                <option value="">Seleccionar empleado</option>
                {employees.map((emp) => (
                  <option key={emp.id} value={emp.id}>
                    {emp.name} - {emp.department}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Tarea
              </label>
              <select
                value={formData.task_id}
                onChange={(e) => setFormData({...formData, task_id: e.target.value})}
                required
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                <option value="">Seleccionar tarea</option>
                {tasks.map((task) => (
                  <option key={task.id} value={task.id}>
                    {task.title} ({task.task_type} - {task.category})
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Horas dedicadas
              </label>
              <input
                type="number"
                step="0.5"
                min="0.5"
                value={formData.hours_spent}
                onChange={(e) => setFormData({...formData, hours_spent: e.target.value})}
                required
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                placeholder="ej: 2.5"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Cliente (opcional)
              </label>
              <input
                type="text"
                value={formData.client}
                onChange={(e) => setFormData({...formData, client: e.target.value})}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                placeholder="Nombre del cliente"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Proyecto (opcional)
              </label>
              <input
                type="text"
                value={formData.project}
                onChange={(e) => setFormData({...formData, project: e.target.value})}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                placeholder="Nombre del proyecto"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Notas (opcional)
              </label>
              <textarea
                value={formData.notes}
                onChange={(e) => setFormData({...formData, notes: e.target.value})}
                rows="3"
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                placeholder="Detalles adicionales sobre el trabajo realizado..."
              />
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full bg-blue-600 text-white py-2 px-4 rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:opacity-50"
            >
              {loading ? 'Guardando...' : 'Registrar Tiempo'}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
};

// Suggestions Component
const Suggestions = () => {
  const [suggestions, setSuggestions] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [employees, setEmployees] = useState([]);
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    suggested_by: '',
    category: '',
    potential_time_saving: ''
  });
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetchSuggestions();
    fetchEmployees();
  }, []);

  const fetchSuggestions = async () => {
    try {
      const response = await axios.get(`${API}/suggestions`);
      setSuggestions(response.data);
    } catch (error) {
      console.error('Error fetching suggestions:', error);
    }
  };

  const fetchEmployees = async () => {
    try {
      const response = await axios.get(`${API}/employees`);
      setEmployees(response.data);
    } catch (error) {
      console.error('Error fetching employees:', error);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      await axios.post(`${API}/suggestions`, {
        ...formData,
        potential_time_saving: formData.potential_time_saving ? parseFloat(formData.potential_time_saving) : null
      });

      fetchSuggestions();
      setShowForm(false);
      setFormData({
        title: '',
        description: '',
        suggested_by: '',
        category: '',
        potential_time_saving: ''
      });
    } catch (error) {
      console.error('Error creating suggestion:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleVote = async (suggestionId) => {
    try {
      await axios.post(`${API}/suggestions/${suggestionId}/vote`);
      fetchSuggestions();
    } catch (error) {
      console.error('Error voting suggestion:', error);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center mb-8">
          <div className="flex items-center">
            <Lightbulb className="h-6 w-6 text-yellow-600 mr-3" />
            <h2 className="text-2xl font-semibold text-gray-900">Centro de Innovación</h2>
          </div>
          <button
            onClick={() => setShowForm(!showForm)}
            className="bg-yellow-600 text-white px-4 py-2 rounded-md hover:bg-yellow-700 flex items-center"
          >
            <Plus className="h-4 w-4 mr-2" />
            Nueva Sugerencia
          </button>
        </div>

        {showForm && (
          <div className="bg-white rounded-lg shadow-sm p-6 mb-8">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Proponer Mejora</h3>
            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Título de la sugerencia
                </label>
                <input
                  type="text"
                  value={formData.title}
                  onChange={(e) => setFormData({...formData, title: e.target.value})}
                  required
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-yellow-500"
                  placeholder="ej: Automatizar reportes semanales"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Descripción detallada
                </label>
                <textarea
                  value={formData.description}
                  onChange={(e) => setFormData({...formData, description: e.target.value})}
                  required
                  rows="4"
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-yellow-500"
                  placeholder="Describe tu idea y cómo implementarla..."
                />
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Sugerida por
                  </label>
                  <select
                    value={formData.suggested_by}
                    onChange={(e) => setFormData({...formData, suggested_by: e.target.value})}
                    required
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-yellow-500"
                  >
                    <option value="">Seleccionar empleado</option>
                    {employees.map((emp) => (
                      <option key={emp.id} value={emp.id}>
                        {emp.name} - {emp.department}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Categoría
                  </label>
                  <input
                    type="text"
                    value={formData.category}
                    onChange={(e) => setFormData({...formData, category: e.target.value})}
                    required
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-yellow-500"
                    placeholder="ej: Automatización, Proceso, Herramienta"
                  />
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Tiempo estimado de ahorro (horas por semana) - Opcional
                </label>
                <input
                  type="number"
                  step="0.5"
                  min="0"
                  value={formData.potential_time_saving}
                  onChange={(e) => setFormData({...formData, potential_time_saving: e.target.value})}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-yellow-500"
                  placeholder="ej: 5"
                />
              </div>

              <div className="flex justify-end space-x-3">
                <button
                  type="button"
                  onClick={() => setShowForm(false)}
                  className="px-4 py-2 text-gray-700 bg-gray-200 rounded-md hover:bg-gray-300"
                >
                  Cancelar
                </button>
                <button
                  type="submit"
                  disabled={loading}
                  className="px-4 py-2 bg-yellow-600 text-white rounded-md hover:bg-yellow-700 disabled:opacity-50"
                >
                  {loading ? 'Guardando...' : 'Enviar Sugerencia'}
                </button>
              </div>
            </form>
          </div>
        )}

        <div className="space-y-6">
          {suggestions.map((suggestion) => (
            <div key={suggestion.id} className="bg-white rounded-lg shadow-sm p-6">
              <div className="flex justify-between items-start mb-4">
                <div className="flex-1">
                  <h3 className="text-lg font-semibold text-gray-900 mb-2">
                    {suggestion.title}
                  </h3>
                  <p className="text-gray-700 mb-3">{suggestion.description}</p>
                  <div className="flex items-center space-x-4 text-sm text-gray-600">
                    <span className="bg-blue-100 text-blue-800 px-2 py-1 rounded">
                      {suggestion.category}
                    </span>
                    <span>{suggestion.status}</span>
                    {suggestion.potential_time_saving && (
                      <span className="text-green-600 font-medium">
                        ~{suggestion.potential_time_saving}h/semana de ahorro
                      </span>
                    )}
                  </div>
                </div>
                <div className="flex items-center space-x-3">
                  <button
                    onClick={() => handleVote(suggestion.id)}
                    className="flex items-center space-x-1 px-3 py-1 bg-green-100 text-green-700 rounded-md hover:bg-green-200"
                  >
                    <ThumbsUp className="h-4 w-4" />
                    <span>{suggestion.votes}</span>
                  </button>
                </div>
              </div>
            </div>
          ))}

          {suggestions.length === 0 && (
            <div className="text-center py-12">
              <Lightbulb className="h-12 w-12 text-gray-400 mx-auto mb-4" />
              <p className="text-gray-600">¡Sé el primero en proponer una mejora!</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

// Navigation Component
const Navigation = () => {
  return (
    <nav className="bg-white shadow-sm border-b">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between h-16">
          <div className="flex">
            <div className="flex space-x-8">
              <NavLink
                to="/"
                className={({ isActive }) =>
                  `inline-flex items-center px-1 pt-1 border-b-2 text-sm font-medium ${
                    isActive
                      ? 'border-blue-500 text-gray-900'
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  }`
                }
              >
                <BarChart className="h-4 w-4 mr-2" />
                Dashboard
              </NavLink>
              <NavLink
                to="/time-entry"
                className={({ isActive }) =>
                  `inline-flex items-center px-1 pt-1 border-b-2 text-sm font-medium ${
                    isActive
                      ? 'border-blue-500 text-gray-900'
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  }`
                }
              >
                <Clock className="h-4 w-4 mr-2" />
                Registrar Tiempo
              </NavLink>
              <NavLink
                to="/suggestions"
                className={({ isActive }) =>
                  `inline-flex items-center px-1 pt-1 border-b-2 text-sm font-medium ${
                    isActive
                      ? 'border-blue-500 text-gray-900'
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  }`
                }
              >
                <Lightbulb className="h-4 w-4 mr-2" />
                Innovación
              </NavLink>
            </div>
          </div>
        </div>
      </div>
    </nav>
  );
};

// Main App Component
function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <Navigation />
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/time-entry" element={<TimeEntry />} />
          <Route path="/suggestions" element={<Suggestions />} />
        </Routes>
      </BrowserRouter>
    </div>
  );
}

export default App;