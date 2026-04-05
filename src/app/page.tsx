'use client'

import { useState, useEffect, useCallback, useRef } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { formatDistanceToNow } from 'date-fns'
import { es } from 'date-fns/locale'
import { toast } from 'sonner'
import { supabase, isSupabaseConfigured } from '@/lib/supabase-client'
import type { RealtimeChannel } from '@supabase/supabase-js'

// shadcn/ui components
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Textarea } from '@/components/ui/textarea'
import { Label } from '@/components/ui/label'
import { Badge } from '@/components/ui/badge'
import { Card, CardContent } from '@/components/ui/card'
import { Sheet, SheetContent, SheetHeader, SheetTitle, SheetDescription, SheetTrigger } from '@/components/ui/sheet'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from '@/components/ui/alert-dialog'
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from '@/components/ui/tooltip'
import { Separator } from '@/components/ui/separator'

// Lucide icons
import {
  Plus,
  Trash2,
  CheckCircle2,
  Circle,
  Wifi,
  WifiOff,
  Users,
  FileText,
  AlertTriangle,
  Activity,
  MapPin,
  Clock,
  LogOut,
  Send,
  Server,
  Database,
  Zap,
  Globe,
  BarChart3,
  Radio,
  RefreshCw,
} from 'lucide-react'

// =====================
// Types
// =====================
interface Reporte {
  id: string
  titulo: string
  descripcion: string
  tipo: string
  usuario: string
  ubicacion: string | null
  resuelto: boolean
  createdAt: string
  updatedAt: string
}

interface Stats {
  total: number
  activos: number
  resueltos: number
  porTipo: { tipo: string; cantidad: number }[]
}

// =====================
// Constants
// =====================
const TIPOS_EVENTO = [
  { nombre: 'Emergencia', color: 'bg-red-500', textColor: 'text-red-600', bgLight: 'bg-red-50', borderColor: 'border-red-200', dotColor: 'bg-red-500' },
  { nombre: 'Tráfico', color: 'bg-amber-500', textColor: 'text-amber-600', bgLight: 'bg-amber-50', borderColor: 'border-amber-200', dotColor: 'bg-amber-500' },
  { nombre: 'Evento', color: 'bg-green-500', textColor: 'text-green-600', bgLight: 'bg-green-50', borderColor: 'border-green-200', dotColor: 'bg-green-500' },
  { nombre: 'Alerta', color: 'bg-orange-500', textColor: 'text-orange-600', bgLight: 'bg-orange-50', borderColor: 'border-orange-200', dotColor: 'bg-orange-500' },
  { nombre: 'Problema Técnico', color: 'bg-slate-500', textColor: 'text-slate-600', bgLight: 'bg-slate-50', borderColor: 'border-slate-200', dotColor: 'bg-slate-500' },
] as const

const ALUMNOS = ['Alumno 1', 'Alumno 2', 'Alumno 3', 'Alumno 4', 'Alumno 5', 'Alumno 6', 'Alumno 7', 'Alumno 8']

// Presence state for connected users
const PRESENCE_CHANNEL = 'distribureport-presence'

function getTipoConfig(tipo: string) {
  return TIPOS_EVENTO.find(t => t.nombre === tipo) || TIPOS_EVENTO[4]
}

function formatRelativeTime(dateStr: string): string {
  try {
    return formatDistanceToNow(new Date(dateStr), { addSuffix: true, locale: es })
  } catch {
    return 'hace un momento'
  }
}

// =====================
// Main Component
// =====================
export default function Home() {
  // Auth state
  const [userName, setUserName] = useState('')
  const [isLoggedIn, setIsLoggedIn] = useState(false)

  // Data state
  const [reportes, setReportes] = useState<Reporte[]>([])
  const [stats, setStats] = useState<Stats>({ total: 0, activos: 0, resueltos: 0, porTipo: [] })
  const [connectedNodes, setConnectedNodes] = useState(1)
  const [connectedUsers, setConnectedUsers] = useState<string[]>([])
  const [activeFilter, setActiveFilter] = useState('Todos')
  const [isLoading, setIsLoading] = useState(false)
  const [isRealtimeConnected, setIsRealtimeConnected] = useState(false)

  // Form state
  const [formOpen, setFormOpen] = useState(false)
  const [formData, setFormData] = useState({
    titulo: '',
    descripcion: '',
    tipo: '',
    ubicacion: '',
  })
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [deleteTarget, setDeleteTarget] = useState<Reporte | null>(null)

  // Refs
  const [isNewReport, setIsNewReport] = useState<string | null>(null)
  const channelRef = useRef<RealtimeChannel | null>(null)
  const presenceChannelRef = useRef<RealtimeChannel | null>(null)

  // =====================
  // Fetch reports from API
  // =====================
  const fetchReportes = useCallback(async (filter?: string) => {
    try {
      const params = new URLSearchParams()
      if (filter && filter !== 'Todos') params.set('tipo', filter)
      const res = await fetch(`/api/reportes?${params.toString()}`)
      const data = await res.json()
      if (data.reportes) setReportes(data.reportes)
      if (data.stats) setStats(data.stats)
    } catch (error) {
      console.error('Error al obtener reportes:', error)
    }
  }, [])

  // =====================
  // Supabase Realtime + Presence (reemplaza Socket.IO)
  // =====================
  useEffect(() => {
    if (!isLoggedIn || !userName || !isSupabaseConfigured || !supabase) return

    // --- 1. Canal de Realtime para cambios en la tabla reports ---
    const reportsChannel = supabase
      .channel('reports-realtime')
      .on(
        'postgres_changes',
        { event: 'INSERT', schema: 'public', table: 'reports' },
        (payload) => {
          const nuevo = payload.new as Reporte
          // Evitar duplicado si fue creado por nosotros mismos
          setReportes(prev => {
            if (prev.some(r => r.id === nuevo.id)) return prev
            return [nuevo, ...prev]
          })
          setStats(prev => ({
            ...prev,
            total: prev.total + 1,
            activos: prev.activos + 1,
          }))
          setIsNewReport(nuevo.id)
          setTimeout(() => setIsNewReport(null), 3000)
          // Notificar solo si NO lo creó el usuario actual
          if (nuevo.usuario !== userName) {
            toast.info(`Nuevo reporte de ${nuevo.usuario}`, {
              description: nuevo.titulo,
              icon: <Radio className="h-4 w-4" />,
            })
          }
        }
      )
      .on(
        'postgres_changes',
        { event: 'DELETE', schema: 'public', table: 'reports' },
        (payload) => {
          const eliminadoId = payload.old as { id: string }
          setReportes(prev => prev.filter(r => r.id !== eliminadoId.id))
          setStats(prev => ({
            ...prev,
            total: Math.max(0, prev.total - 1),
          }))
          fetchReportes(activeFilter)
          toast.warning('Reporte eliminado', {
            icon: <Trash2 className="h-4 w-4" />,
          })
        }
      )
      .on(
        'postgres_changes',
        { event: 'UPDATE', schema: 'public', table: 'reports' },
        (payload) => {
          const actualizado = payload.new as Reporte
          setReportes(prev =>
            prev.map(r => (r.id === actualizado.id ? actualizado : r))
          )
          fetchReportes(activeFilter)
          if (actualizado.resuelto) {
            toast.success('Reporte resuelto', {
              description: actualizado.titulo,
              icon: <CheckCircle2 className="h-4 w-4 text-green-500" />,
            })
          } else {
            toast.info('Reporte reactivado', {
              description: actualizado.titulo,
              icon: <Circle className="h-4 w-4 text-amber-500" />,
            })
          }
        }
      )
      .subscribe((status) => {
        console.log('[Supabase Realtime] Status:', status)
        if (status === 'SUBSCRIBED') {
          setIsRealtimeConnected(true)
        } else {
          setIsRealtimeConnected(false)
        }
      })

    channelRef.current = reportsChannel

    // --- 2. Canal de Presence para rastrear nodos conectados ---
    const presenceChannel = supabase.channel(PRESENCE_CHANNEL, {
      config: { presence: { key: userName } },
    })

    presenceChannel
      .on('presence', { event: 'sync' }, () => {
        // Obtener lista de usuarios conectados
        const state = presenceChannel.presenceState()
        const users = Object.keys(state) as string[]
        setConnectedUsers(users)
        setConnectedNodes(Math.max(1, users.length))
      })
      .on('presence', { event: 'join' }, ({ key }) => {
        if (key !== userName) {
          toast.success(`${key} se ha conectado`, {
            description: 'Nuevo nodo en la red distribuida',
            icon: <Users className="h-4 w-4" />,
          })
        }
      })
      .on('presence', { event: 'leave' }, ({ key }) => {
        if (key !== userName) {
          toast.error(`${key} se ha desconectado`, {
            description: 'Nodo removido de la red',
            icon: <Users className="h-4 w-4" />,
          })
        }
      })
      .subscribe(async (status) => {
        if (status === 'SUBSCRIBED') {
          // Registrar nuestro nodo en la red distribuida
          await presenceChannel.track({
            name: userName,
            connected_at: new Date().toISOString(),
          })
        }
      })

    presenceChannelRef.current = presenceChannel

    // Cleanup al desmontar
    return () => {
      reportsChannel.unsubscribe()
      presenceChannel.untrack()
      presenceChannel.unsubscribe()
    }
  }, [isLoggedIn, userName, activeFilter, fetchReportes])

  // Cargar datos iniciales después del login
  useEffect(() => {
    if (isLoggedIn) {
      setIsLoading(true)
      fetchReportes(activeFilter).finally(() => setIsLoading(false))
    }
  }, [isLoggedIn, activeFilter, fetchReportes])

  // =====================
  // Handlers
  // =====================
  const handleLogin = () => {
    if (!userName.trim()) {
      toast.error('Ingresa tu nombre de usuario')
      return
    }
    setIsLoggedIn(true)
  }

  const handleDisconnect = () => {
    // Limpiar canales de Supabase
    if (channelRef.current) channelRef.current.unsubscribe()
    if (presenceChannelRef.current) {
      presenceChannelRef.current.untrack()
      presenceChannelRef.current.unsubscribe()
    }
    channelRef.current = null
    presenceChannelRef.current = null
    setIsLoggedIn(false)
    setIsRealtimeConnected(false)
    setUserName('')
    setReportes([])
    setStats({ total: 0, activos: 0, resueltos: 0, porTipo: [] })
    setConnectedNodes(1)
    setConnectedUsers([])
    setActiveFilter('Todos')
    toast.info('Te has desconectado', { icon: <LogOut className="h-4 w-4" /> })
  }

  const handleCreateReport = async () => {
    if (!formData.titulo.trim() || !formData.descripcion.trim() || !formData.tipo) {
      toast.error('Completa todos los campos obligatorios')
      return
    }
    setIsSubmitting(true)
    try {
      const res = await fetch('/api/reportes', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          titulo: formData.titulo,
          descripcion: formData.descripcion,
          tipo: formData.tipo,
          usuario: userName,
          ubicacion: formData.ubicacion || null,
        }),
      })
      const data = await res.json()
      if (res.ok && data.reporte) {
        toast.success('Reporte creado exitosamente', {
          description: data.reporte.titulo,
          icon: <CheckCircle2 className="h-4 w-4 text-green-500" />,
        })
        setFormData({ titulo: '', descripcion: '', tipo: '', ubicacion: '' })
        setFormOpen(false)
        fetchReportes(activeFilter)
      } else {
        toast.error('Error al crear reporte', { description: data.error || 'Intenta de nuevo' })
      }
    } catch {
      toast.error('Error de conexión', { description: 'No se pudo crear el reporte' })
    } finally {
      setIsSubmitting(false)
    }
  }

  const handleDeleteReport = async (reporte: Reporte) => {
    try {
      const res = await fetch(`/api/reportes?id=${reporte.id}`, { method: 'DELETE' })
      const data = await res.json()
      if (res.ok) {
        setReportes(prev => prev.filter(r => r.id !== reporte.id))
        fetchReportes(activeFilter)
        toast.success('Reporte eliminado', { icon: <Trash2 className="h-4 h-4" /> })
      } else {
        toast.error('Error al eliminar', { description: data.error || 'Intenta de nuevo' })
      }
    } catch {
      toast.error('Error de conexión')
    }
    setDeleteTarget(null)
  }

  const handleToggleResolved = async (reporte: Reporte) => {
    const newStatus = !reporte.resuelto
    try {
      const res = await fetch(`/api/reportes/${reporte.id}`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ resuelto: newStatus }),
      })
      const data = await res.json()
      if (res.ok && data.reporte) {
        setReportes(prev => prev.map(r => (r.id === reporte.id ? { ...r, resuelto: newStatus } : r)))
        fetchReportes(activeFilter)
      } else {
        toast.error('Error al actualizar', { description: data.error || 'Intenta de nuevo' })
      }
    } catch {
      toast.error('Error de conexión')
    }
  }

  // =====================
  // Filtered reports
  // =====================
  const filteredReportes =
    activeFilter === 'Todos'
      ? reportes
      : reportes.filter(r => r.tipo === activeFilter)

  // =====================
  // Render: Login Screen
  // =====================
  if (!isLoggedIn) {
    return (
      <div className="min-h-screen login-gradient flex items-center justify-center p-4">
        <motion.div
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, ease: 'easeOut' }}
          className="w-full max-w-md"
        >
          <Card className="border-0 shadow-2xl overflow-hidden">
            <div className="h-2 bg-gradient-to-r from-red-500 via-amber-500 via-green-500 to-slate-500" />
            <CardContent className="p-8 pt-10 flex flex-col items-center text-center gap-6">
              {/* Logo */}
              <motion.div initial={{ scale: 0.8, opacity: 0 }} animate={{ scale: 1, opacity: 1 }} transition={{ delay: 0.2, duration: 0.5 }}>
                <div className="relative">
                  <img src="/logo.png" alt="DistribuReport Logo" className="w-24 h-24 mx-auto object-contain" />
                  <div className="absolute -bottom-1 -right-1 w-6 h-6 bg-green-500 rounded-full border-2 border-white flex items-center justify-center">
                    <Wifi className="w-3 h-3 text-white" />
                  </div>
                </div>
              </motion.div>

              {/* App Name */}
              <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.3, duration: 0.5 }} className="space-y-2">
                <h1 className="text-3xl font-bold tracking-tight gradient-text">DistribuReport</h1>
                <p className="text-sm text-muted-foreground font-medium">Sistema Distribuido de Reportes en Tiempo Real</p>
              </motion.div>

              <Separator className="w-16" />

              {/* Connection Status */}
              <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.4 }}>
                <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-green-50 border border-green-200 text-green-700 text-sm">
                  <div className="w-2 h-2 rounded-full bg-green-500 pulse-dot" />
                  <span className="font-medium">Supabase Realtime Listo</span>
                </div>
              </motion.div>

              {/* User Name Input */}
              <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.5 }} className="w-full space-y-4">
                <div className="space-y-2">
                  <Label htmlFor="username" className="text-sm font-medium">Nombre de usuario</Label>
                  <Input id="username" placeholder="Ingresa tu nombre..." value={userName} onChange={e => setUserName(e.target.value)} onKeyDown={e => e.key === 'Enter' && handleLogin()} className="h-12 text-base" />
                </div>
                <div className="space-y-2">
                  <p className="text-xs text-muted-foreground">Selecciona rápidamente:</p>
                  <div className="grid grid-cols-4 gap-2">
                    {ALUMNOS.map(alumno => (
                      <Button key={alumno} variant={userName === alumno ? 'default' : 'outline'} size="sm" onClick={() => setUserName(alumno)} className="text-xs h-10 font-medium">
                        {alumno}
                      </Button>
                    ))}
                  </div>
                </div>
              </motion.div>

              {/* Connect Button */}
              <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.6 }} className="w-full">
                <Button onClick={handleLogin} disabled={!userName.trim()} className="w-full h-12 text-base font-semibold gap-2" size="lg">
                  <Send className="w-4 h-4" /> Conectar
                </Button>
              </motion.div>

              {/* Info Section */}
              <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.7 }} className="w-full mt-4">
                <div className="bg-muted/50 rounded-xl p-4 space-y-3">
                  <h3 className="text-sm font-semibold text-foreground flex items-center gap-2">
                    <Globe className="w-4 h-4 text-primary" /> ¿Qué demuestra este sistema?
                  </h3>
                  <div className="grid grid-cols-1 gap-2 text-xs text-muted-foreground">
                    {[
                      { icon: Server, text: 'Arquitectura Cliente-Servidor con API REST' },
                      { icon: Database, text: 'Base de Datos Distribuida (Supabase / PostgreSQL)' },
                      { icon: Zap, text: 'Comunicación en Tiempo Real (Supabase Realtime)' },
                      { icon: BarChart3, text: 'Concurrencia y Sincronización Multi-Nodo' },
                    ].map(({ icon: Icon, text }) => (
                      <div key={text} className="flex items-start gap-2">
                        <Icon className="w-3.5 h-3.5 mt-0.5 text-primary shrink-0" />
                        <span>{text}</span>
                      </div>
                    ))}
                  </div>
                </div>
              </motion.div>
            </CardContent>
          </Card>
        </motion.div>
      </div>
    )
  }

  // =====================
  // Render: Main Dashboard
  // =====================
  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="sticky top-0 z-40 bg-background/80 backdrop-blur-xl border-b">
        <div className="max-w-4xl mx-auto px-4 h-14 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <img src="/logo.png" alt="Logo" className="w-8 h-8 object-contain" />
            <div className="hidden sm:block">
              <h1 className="text-sm font-bold leading-none">DistribuReport</h1>
              <p className="text-[10px] text-muted-foreground">Tiempo Real</p>
            </div>
          </div>

          <div className="flex items-center gap-2 sm:gap-3">
            {/* Connected Users */}
            <Tooltip>
              <TooltipTrigger asChild>
                <div className="flex items-center gap-1.5 px-2.5 py-1.5 rounded-full bg-muted text-xs font-medium cursor-default">
                  <Users className="w-3.5 h-3.5" />
                  <span className="hidden sm:inline">{connectedNodes} nodo{connectedNodes !== 1 ? 's' : ''}</span>
                  <span className="sm:hidden">{connectedNodes}</span>
                </div>
              </TooltipTrigger>
              <TooltipContent>
                <div className="text-xs">
                  <p className="font-semibold mb-1">Nodos conectados:</p>
                  {connectedUsers.length > 0 ? (
                    <ul className="space-y-0.5">
                      {connectedUsers.map((u, i) => (
                        <li key={i} className="flex items-center gap-1.5">
                          <div className="w-1.5 h-1.5 rounded-full bg-green-500" /> {u}
                        </li>
                      ))}
                    </ul>
                  ) : (
                    <p className="text-muted-foreground">Cargando...</p>
                  )}
                </div>
              </TooltipContent>
            </Tooltip>

            {/* User Name */}
            <div className="flex items-center gap-2 px-3 py-1.5 rounded-full bg-primary/5 border border-primary/10">
              <div className="w-2 h-2 rounded-full bg-green-500 pulse-dot" />
              <span className="text-xs font-semibold text-primary">{userName}</span>
            </div>

            {/* Connection Status */}
            <div className="flex items-center">
              {isRealtimeConnected ? (
                <Wifi className="w-4 h-4 text-green-500" />
              ) : (
                <WifiOff className="w-4 h-4 text-red-500" />
              )}
            </div>

            {/* Disconnect */}
            <Tooltip>
              <TooltipTrigger asChild>
                <Button variant="ghost" size="icon" className="h-9 w-9 text-muted-foreground hover:text-destructive" onClick={handleDisconnect}>
                  <LogOut className="w-4 h-4" />
                </Button>
              </TooltipTrigger>
              <TooltipContent>Desconectar</TooltipContent>
            </Tooltip>
          </div>
        </div>
      </header>

      <main className="max-w-4xl mx-auto px-4 pb-24">
        {/* Stats Bar */}
        <div className="py-4">
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
            {[
              { icon: FileText, label: 'Total', value: stats.total, bg: 'bg-blue-50', text: 'text-blue-600' },
              { icon: AlertTriangle, label: 'Activos', value: stats.activos, bg: 'bg-amber-50', text: 'text-amber-600' },
              { icon: CheckCircle2, label: 'Resueltos', value: stats.resueltos, bg: 'bg-green-50', text: 'text-green-600' },
              { icon: Activity, label: 'Nodos', value: connectedNodes, bg: 'bg-purple-50', text: 'text-purple-600' },
            ].map((stat, i) => (
              <motion.div key={stat.label} initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 + i * 0.05 }}>
                <div className="rounded-xl border bg-card p-3 sm:p-4 flex items-center gap-3">
                  <div className={`w-9 h-9 rounded-lg ${stat.bg} flex items-center justify-center shrink-0`}>
                    <stat.icon className={`w-4.5 h-4.5 ${stat.text}`} />
                  </div>
                  <div>
                    <p className="text-lg font-bold leading-none">{stat.value}</p>
                    <p className="text-[11px] text-muted-foreground mt-0.5">{stat.label}</p>
                  </div>
                </div>
              </motion.div>
            ))}
          </div>
        </div>

        {/* Filter Tabs */}
        <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.3 }} className="pb-4">
          <div className="flex gap-2 overflow-x-auto no-scrollbar pb-1">
            <Button variant={activeFilter === 'Todos' ? 'default' : 'outline'} size="sm" onClick={() => setActiveFilter('Todos')} className="shrink-0 h-9 text-xs font-medium">
              Todos
              {stats.total > 0 && <Badge variant="secondary" className="ml-1.5 text-[10px] h-5 px-1.5">{stats.total}</Badge>}
            </Button>
            {TIPOS_EVENTO.map(tipo => {
              const count = stats.porTipo.find(p => p.tipo === tipo.nombre)?.cantidad || 0
              return (
                <Button key={tipo.nombre} variant={activeFilter === tipo.nombre ? 'default' : 'outline'} size="sm" onClick={() => setActiveFilter(tipo.nombre)} className={`shrink-0 h-9 text-xs font-medium gap-1.5 ${activeFilter === tipo.nombre ? tipo.color + ' text-white hover:opacity-90' : ''}`}>
                  <div className={`w-2 h-2 rounded-full ${tipo.dotColor}`} />
                  {tipo.nombre}
                  {count > 0 && <Badge variant="secondary" className="ml-1 text-[10px] h-5 px-1.5">{count}</Badge>}
                </Button>
              )
            })}
          </div>
        </motion.div>

        {/* Report List */}
        <div className="space-y-3">
          {isLoading ? (
            <div className="flex flex-col items-center justify-center py-16 gap-3">
              <RefreshCw className="w-6 h-6 text-muted-foreground animate-spin" />
              <p className="text-sm text-muted-foreground">Cargando reportes...</p>
            </div>
          ) : filteredReportes.length === 0 ? (
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="flex flex-col items-center justify-center py-20 gap-4">
              <div className="w-16 h-16 rounded-2xl bg-muted flex items-center justify-center">
                <FileText className="w-8 h-8 text-muted-foreground" />
              </div>
              <div className="text-center space-y-1">
                <p className="text-base font-semibold text-foreground">{activeFilter === 'Todos' ? 'No hay reportes aún' : `No hay reportes de tipo ${activeFilter}`}</p>
                <p className="text-sm text-muted-foreground">Crea tu primer reporte usando el botón de abajo</p>
              </div>
            </motion.div>
          ) : (
            <AnimatePresence mode="popLayout">
              {filteredReportes.map(reporte => {
                const tipoConfig = getTipoConfig(reporte.tipo)
                return (
                  <motion.div key={reporte.id} layout initial={isNewReport === reporte.id ? { opacity: 0, y: -20, scale: 0.95 } : { opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0, scale: 1 }} exit={{ opacity: 0, scale: 0.95, transition: { duration: 0.2 } }} transition={{ duration: 0.3, type: 'spring', stiffness: 300, damping: 30 }}>
                    <Card className={`overflow-hidden transition-all ${isNewReport === reporte.id ? 'ring-2 ring-primary/30 shadow-lg' : ''} ${reporte.resuelto ? 'opacity-70' : ''}`}>
                      <div className="flex">
                        <div className={`w-1.5 shrink-0 ${reporte.resuelto ? 'bg-green-400' : tipoConfig.color} type-bar-shimmer`} />
                        <CardContent className="flex-1 p-4 gap-3">
                          <div className="flex items-start justify-between gap-2">
                            <div className="flex-1 min-w-0">
                              <h3 className={`text-sm font-semibold leading-tight ${reporte.resuelto ? 'line-through text-muted-foreground' : ''}`}>{reporte.titulo}</h3>
                              <p className="text-xs text-muted-foreground mt-1 line-clamp-2">{reporte.descripcion}</p>
                            </div>
                          </div>
                          <div className="flex items-center gap-2 flex-wrap mt-3">
                            <Badge className={`${tipoConfig.bgLight} ${tipoConfig.textColor} border-0 text-[10px] px-2 py-0.5 font-medium`}>{reporte.tipo}</Badge>
                            {reporte.resuelto && <Badge className="bg-green-50 text-green-600 border-0 text-[10px] px-2 py-0.5 font-medium"><CheckCircle2 className="w-3 h-3 mr-1" /> Resuelto</Badge>}
                            <div className="flex items-center gap-1 text-[11px] text-muted-foreground ml-auto">
                              <span className="font-medium">{reporte.usuario}</span>
                              <span>·</span>
                              <span className="flex items-center gap-0.5"><Clock className="w-3 h-3" /> {formatRelativeTime(reporte.createdAt)}</span>
                            </div>
                          </div>
                          {reporte.ubicacion && (
                            <div className="flex items-center gap-1.5 text-[11px] text-muted-foreground mt-2">
                              <MapPin className="w-3 h-3" /> <span>{reporte.ubicacion}</span>
                            </div>
                          )}
                          <div className="flex items-center gap-2 mt-3 pt-3 border-t">
                            <Button variant="ghost" size="sm" className="h-8 text-xs gap-1.5" onClick={() => handleToggleResolved(reporte)}>
                              {reporte.resuelto ? (<><Circle className="w-3.5 h-3.5 text-amber-500" /> Reactivar</>) : (<><CheckCircle2 className="w-3.5 h-3.5 text-green-500" /> Resolver</>)}
                            </Button>
                            <div className="flex-1" />
                            <Button variant="ghost" size="sm" className="h-8 text-xs gap-1.5 text-destructive hover:text-destructive hover:bg-destructive/10" onClick={() => setDeleteTarget(reporte)}>
                              <Trash2 className="w-3.5 h-3.5" /> Eliminar
                            </Button>
                          </div>
                        </CardContent>
                      </div>
                    </Card>
                  </motion.div>
                )
              })}
            </AnimatePresence>
          )}
        </div>
      </main>

      {/* Floating Action Button (FAB) + Sheet */}
      <div className="fixed bottom-6 right-6 z-50">
        <Sheet open={formOpen} onOpenChange={setFormOpen}>
          <SheetTrigger asChild>
            <motion.div whileHover={{ scale: 1.1 }} whileTap={{ scale: 0.9 }}>
              <Button size="lg" className="h-14 w-14 rounded-full shadow-xl shadow-primary/25">
                <Plus className="w-6 h-6" />
              </Button>
            </motion.div>
          </SheetTrigger>
          <SheetContent side="bottom" className="rounded-t-2xl max-h-[90vh]">
            <SheetHeader className="px-6 pt-6 pb-0">
              <SheetTitle className="text-lg font-bold">Crear Nuevo Reporte</SheetTitle>
              <SheetDescription>Completa los campos para reportar un incidente en tiempo real</SheetDescription>
            </SheetHeader>
            <div className="px-6 py-4 space-y-4 overflow-y-auto max-h-[calc(90vh-120px)]">
              <div className="space-y-2">
                <Label htmlFor="titulo" className="text-sm font-medium">Título <span className="text-destructive">*</span></Label>
                <Input id="titulo" placeholder="Ej: Accidente en Edificio A" value={formData.titulo} onChange={e => setFormData(prev => ({ ...prev, titulo: e.target.value }))} className="h-11" />
              </div>
              <div className="space-y-2">
                <Label htmlFor="descripcion" className="text-sm font-medium">Descripción <span className="text-destructive">*</span></Label>
                <Textarea id="descripcion" placeholder="Describe el incidente con detalle..." value={formData.descripcion} onChange={e => setFormData(prev => ({ ...prev, descripcion: e.target.value }))} className="min-h-[80px] resize-none" />
              </div>
              <div className="space-y-2">
                <Label className="text-sm font-medium">Tipo de Evento <span className="text-destructive">*</span></Label>
                <Select value={formData.tipo} onValueChange={value => setFormData(prev => ({ ...prev, tipo: value }))}>
                  <SelectTrigger className="w-full h-11"><SelectValue placeholder="Selecciona un tipo..." /></SelectTrigger>
                  <SelectContent>
                    {TIPOS_EVENTO.map(tipo => (
                      <SelectItem key={tipo.nombre} value={tipo.nombre}>
                        <div className="flex items-center gap-2"><div className={`w-2.5 h-2.5 rounded-full ${tipo.dotColor}`} /> {tipo.nombre}</div>
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              {formData.tipo && (
                <motion.div initial={{ opacity: 0, height: 0 }} animate={{ opacity: 1, height: 'auto' }}>
                  <div className={`flex items-center gap-2 px-3 py-2 rounded-lg border ${getTipoConfig(formData.tipo).bgLight} ${getTipoConfig(formData.tipo).borderColor}`}>
                    <div className={`w-3 h-3 rounded-full ${getTipoConfig(formData.tipo).dotColor}`} />
                    <span className={`text-xs font-medium ${getTipoConfig(formData.tipo).textColor}`}>{formData.tipo}</span>
                  </div>
                </motion.div>
              )}
              <div className="space-y-2">
                <Label htmlFor="ubicacion" className="text-sm font-medium">Ubicación <span className="text-muted-foreground font-normal">(opcional)</span></Label>
                <Input id="ubicacion" placeholder="Ej: Campus Norte, Aula 301" value={formData.ubicacion} onChange={e => setFormData(prev => ({ ...prev, ubicacion: e.target.value }))} className="h-11" />
              </div>
              <div className="pt-2 pb-4">
                <Button onClick={handleCreateReport} disabled={isSubmitting || !formData.titulo.trim() || !formData.descripcion.trim() || !formData.tipo} className="w-full h-12 text-sm font-semibold gap-2">
                  {isSubmitting ? <RefreshCw className="w-4 h-4 animate-spin" /> : <Send className="w-4 h-4" />}
                  Crear Reporte
                </Button>
              </div>
            </div>
          </SheetContent>
        </Sheet>
      </div>

      {/* Delete Confirmation Dialog */}
      {deleteTarget && (
        <AlertDialog open={!!deleteTarget} onOpenChange={open => !open && setDeleteTarget(null)}>
          <AlertDialogContent>
            <AlertDialogHeader>
              <AlertDialogTitle>¿Eliminar reporte?</AlertDialogTitle>
              <AlertDialogDescription>Esta acción no se puede deshacer. Se eliminará el reporte &quot;{deleteTarget.titulo}&quot; permanentemente.</AlertDialogDescription>
            </AlertDialogHeader>
            <AlertDialogFooter>
              <AlertDialogCancel onClick={() => setDeleteTarget(null)}>Cancelar</AlertDialogCancel>
              <AlertDialogAction className="bg-destructive text-white hover:bg-destructive/90" onClick={() => handleDeleteReport(deleteTarget)}>Eliminar</AlertDialogAction>
            </AlertDialogFooter>
          </AlertDialogContent>
        </AlertDialog>
      )}
    </div>
  )
}
