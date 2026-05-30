import { useEffect, useState } from 'react'
import { Box, Grid, Typography, Paper } from '@mui/material'
import API from '../api/client'
import AgentForm from '../components/AgentForm'
import AgentList from '../components/AgentList'
import WorkflowBuilder from '../components/WorkflowBuilder'
import LogsPanel from '../components/LogsPanel'

export default function Dashboard() {
  const [agents, setAgents] = useState([])

  const fetchAgents = async () => {
    try {
      const res = await API.get('/agents')
      setAgents(res.data)
    } catch (err) {
      console.error('Failed to load agents', err)
    }
  }

  useEffect(() => {
    fetchAgents()
  }, [])

  return (
    <Box sx={{ p: 4, background: '#f5f5f5', minHeight: '100vh' }}>
      <Typography variant="h4" fontWeight="bold" mb={3}>
        AI Agent Orchestration Platform
      </Typography>

      <Grid container spacing={3}>
        <Grid item xs={12} md={4}>
          <Paper sx={{ p: 3, borderRadius: 4 }}>
            <AgentForm onAgentCreated={fetchAgents} />
          </Paper>
        </Grid>

        <Grid item xs={12} md={8}>
          <Paper sx={{ p: 3, borderRadius: 4 }}>
            <AgentList agents={agents} onAgentDeleted={fetchAgents} />
          </Paper>
        </Grid>

        <Grid item xs={12}>
          <Paper sx={{ p: 3, borderRadius: 4 }}>
            <WorkflowBuilder />
          </Paper>
        </Grid>

        <Grid item xs={12}>
          <Paper sx={{ p: 3, borderRadius: 4 }}>
            <LogsPanel />
          </Paper>
        </Grid>
      </Grid>
    </Box>
  )
}