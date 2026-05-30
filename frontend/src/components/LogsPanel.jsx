import { useEffect, useState } from 'react'
import {
  Typography,
  Card,
  CardContent,
  Stack,
  Button,
  CardActions
} from '@mui/material'
import API from '../api/client'

export default function LogsPanel() {
  const [logs, setLogs] = useState([])

  const clearLogs = async () => {
    try {
      await API.delete('/messages')
      setLogs([])
    } catch (error) {
      console.error('Failed to clear logs', error)
      alert('Unable to clear logs. Please try again.')
    }
  }

  useEffect(() => {
    const fetchHistory = async () => {
      try {
        const response = await API.get('/messages')
        setLogs(response.data)
      } catch (error) {
        console.error('Failed to load message history', error)
      }
    }

    fetchHistory()

    const ws = new WebSocket(
      'ws://localhost:8000/ws/logs'
    )

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data)

      setLogs((prev) => [data, ...prev])
    }

    return () => ws.close()
  }, [])

  return (
    <div>
      <Typography variant="h6" mb={2}>
        Live Agent Logs
      </Typography>

      <CardActions sx={{ mb: 2, p: 0 }}>
        <Button color="error" size="small" onClick={clearLogs}>
          Clear Logs
        </Button>
      </CardActions>

      <Stack spacing={2}>
        {logs.map((log, index) => (
          <Card key={index}>
            <CardContent>
              <Typography>
                <strong>{log.sender}</strong>
                {' → '}
                <strong>{log.receiver}</strong>
              </Typography>

              <Typography variant="body2">
                {log.content}
              </Typography>
            </CardContent>
          </Card>
        ))}
      </Stack>
    </div>
  )
}