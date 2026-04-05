// ============================================================
// DistribuReport — WebSocket Service
// Mini-servicio de comunicación en tiempo real
// Demuestra: Concurrencia, Sistemas Distribuidos, Tiempo Real
// ============================================================

import { createServer } from 'http'
import { Server } from 'socket.io'

const httpServer = createServer()

const io = new Server(httpServer, {
  // DO NOT change the path — used by Caddy to forward requests
  path: '/',
  cors: {
    origin: '*',
    methods: ['GET', 'POST'],
  },
  pingTimeout: 60000,
  pingInterval: 25000,
})

// ==========================================
// Tipos de datos distribuidos
// ==========================================

interface ConnectedUser {
  id: string       // Socket ID (identificador único del nodo)
  nombre: string   // Nombre del alumno (ej: "Alumno 1")
  connectedAt: Date
}

interface ReportEvent {
  id: string
  action: 'crear' | 'eliminar' | 'actualizar'
  reporte: {
    id: string
    titulo: string
    tipo: string
    usuario: string
  }
  timestamp: Date
  nodeId: string  // ID del nodo que originó el evento
}

// ==========================================
// Estado distribuido del sistema
// ==========================================

const connectedNodes = new Map<string, ConnectedUser>()
const generateId = () => Math.random().toString(36).substring(2, 11)

// ==========================================
// Eventos de conexión — Demo de nodos distribuidos
// ==========================================

io.on('connection', (socket) => {
  console.log(`[Nodo] Nuevo nodo conectado: ${socket.id}`)
  console.log(`[Distribuido] Total de nodos activos: ${connectedNodes.size + 1}`)

  // Emitir estado actual al nuevo nodo
  socket.emit('system-status', {
    totalNodes: connectedNodes.size + 1,
    message: `Te has conectado como nodo #${connectedNodes.size + 1}`,
  })

  // ------------------------------------------
  // Evento: Un usuario (alumno) se une
  // ------------------------------------------
  socket.on('join', (data: { nombre: string }) => {
    const { nombre } = data

    const user: ConnectedUser = {
      id: socket.id,
      nombre,
      connectedAt: new Date(),
    }

    // Registrar nodo en el sistema distribuido
    connectedNodes.set(socket.id, user)

    // Notificar a TODOS los nodos que un nuevo nodo se unió
    // Esto demuestra comunicación distribuida
    const event: ReportEvent = {
      id: generateId(),
      action: 'crear',
      reporte: { id: socket.id, titulo: `${nombre} se conectó`, tipo: 'Evento', usuario: 'Sistema' },
      timestamp: new Date(),
      nodeId: 'system',
    }
    io.emit('node-joined', { user, event })
    io.emit('nodes-update', { nodes: getNodesList() })

    console.log(`[Nodo] ${nombre} registrado — Nodos activos: ${connectedNodes.size}`)
  })

  // ------------------------------------------
  // Evento: Nuevo reporte creado (broadcast distribuido)
  // ------------------------------------------
  socket.on('new-report', (data: { reporte: unknown }) => {
    console.log(`[Reporte] Nuevo reporte del nodo ${socket.id}`)
    // Broadcast a todos los nodos conectados — actualización en tiempo real
    io.emit('report-created', data)
  })

  // ------------------------------------------
  // Evento: Reporte eliminado
  // ------------------------------------------
  socket.on('delete-report', (data: { id: string }) => {
    console.log(`[Reporte] Reporte eliminado del nodo ${socket.id}`)
    io.emit('report-deleted', data)
  })

  // ------------------------------------------
  // Evento: Reporte actualizado (cambio de estado)
  // ------------------------------------------
  socket.on('update-report', (data: { id: string; resuelto: boolean }) => {
    console.log(`[Reporte] Reporte actualizado del nodo ${socket.id}`)
    io.emit('report-updated', data)
  })

  // ------------------------------------------
  // Evento: Solicitud de sincronización
  // ------------------------------------------
  socket.on('sync-request', () => {
    // Enviar lista actual de nodos al solicitante
    socket.emit('nodes-update', { nodes: getNodesList() })
    console.log(`[Sync] Nodo ${socket.id} solicitó sincronización`)
  })

  // ------------------------------------------
  // Evento: Desconexión de un nodo
  // ------------------------------------------
  socket.on('disconnect', () => {
    const user = connectedNodes.get(socket.id)

    if (user) {
      // Remover nodo del sistema distribuido
      connectedNodes.delete(socket.id)

      // Notificar a todos los nodos que un nodo se desconectó
      const event: ReportEvent = {
        id: generateId(),
        action: 'eliminar',
        reporte: { id: socket.id, titulo: `${user.nombre} se desconectó`, tipo: 'Alerta', usuario: 'Sistema' },
        timestamp: new Date(),
        nodeId: 'system',
      }
      io.emit('node-left', { user, event })
      io.emit('nodes-update', { nodes: getNodesList() })

      console.log(`[Nodo] ${user.nombre} desconectado — Nodos activos: ${connectedNodes.size}`)
    } else {
      console.log(`[Nodo] Nodo desconectado: ${socket.id}`)
    }
  })

  // Manejar errores de socket
  socket.on('error', (error) => {
    console.error(`[Error] Socket ${socket.id}:`, error)
  })
})

// ==========================================
// Funciones auxiliares
// ==========================================

function getNodesList() {
  return Array.from(connectedNodes.values()).map(u => ({
    id: u.id,
    nombre: u.nombre,
    connectedAt: u.connectedAt,
  }))
}

// ==========================================
// Iniciar servidor en puerto 3003
// ==========================================

const PORT = 3003
httpServer.listen(PORT, () => {
  console.log(`╔══════════════════════════════════════════════╗`)
  console.log(`║  DistribuReport — WebSocket Server            ║`)
  console.log(`║  Sistema Distribuido de Reportes en Tiempo Real║`)
  console.log(`║  Puerto: ${PORT}                               ║`)
  console.log(`╚══════════════════════════════════════════════╝`)
})

// Graceful shutdown
process.on('SIGTERM', () => {
  console.log('[Shutdown] Cerrando servidor WebSocket...')
  httpServer.close(() => process.exit(0))
})

process.on('SIGINT', () => {
  console.log('[Shutdown] Cerrando servidor WebSocket...')
  httpServer.close(() => process.exit(0))
})
