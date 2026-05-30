import { useCallback, useEffect, useState } from 'react'
import {
  addEdge,
  Background,
  Controls,
  ReactFlow,
  useEdgesState,
  useNodesState
} from 'reactflow'
import 'reactflow/dist/style.css'

import {
  Button,
  Stack,
  Typography,
  TextField,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Box
} from '@mui/material'
import { v4 as uuidv4 } from 'uuid'
import API from '../api/client'

export default function WorkflowBuilder() {
  const [nodes, setNodes, onNodesChange] = useNodesState([])
  const [edges, setEdges, onEdgesChange] = useEdgesState([])
  const [task, setTask] = useState('')
  const [agents, setAgents] = useState([])

  useEffect(() => {
    const loadAgents = async () => {
      try {
        const res = await API.get('/agents')
        setAgents(res.data.filter((agent) => agent.name && agent.system_prompt))
      } catch (error) {
        console.error('Failed to load agents for workflow builder', error)
      }
    }

    loadAgents()
  }, [])

  const onConnect = useCallback(
    (params) => setEdges((eds) => addEdge(params, eds)),
    [setEdges]
  )

  const addNode = () => {
    const defaultLabel = agents[0]?.name || `Agent ${nodes.length + 1}`
    const node = {
      id: uuidv4(),
      type: 'default',
      position: {
        x: Math.random() * 500,
        y: Math.random() * 300
      },
      data: {
        label: defaultLabel
      }
    }

    setNodes((prev) => [...prev, node])
  }

  const saveWorkflow = async () => {
    try {
      await API.post('/workflows', {
        name: 'workflow',
        nodes,
        edges
      })

      alert('Workflow saved')
    } catch (error) {
      console.error(error)
      alert('Failed to save workflow')
    }
  }

  const runWorkflow = async () => {
    try {
      await API.post('/workflow/run', {
        nodes,
        edges,
        input: task
      })

      alert('Workflow execution started')
    } catch (error) {
      console.error(error)
      alert('Failed to start workflow')
    }
  }

  return (
    <div>
      <Typography variant="h6" mb={2}>
        Workflow Builder
      </Typography>

      <Stack direction="column" spacing={2} mb={2}>
        <TextField
          label="Workflow Task"
          value={task}
          onChange={(event) => setTask(event.target.value)}
          placeholder="Describe the task for this workflow"
          fullWidth
        />

        {nodes.length > 0 && (
          <Box>
            <Typography variant="subtitle1" mb={1}>
              Agent node assignment
            </Typography>
            <Stack spacing={2}>
              {nodes.map((node) => (
                <FormControl fullWidth key={node.id}>
                  <InputLabel>{node.data.label || 'Select agent'}</InputLabel>
                  <Select
                    value={node.data.label}
                    label={node.data.label || 'Select agent'}
                    onChange={(event) => {
                      const selectedLabel = event.target.value
                      setNodes((prev) => prev.map((item) => item.id === node.id ? {
                        ...item,
                        data: {
                          ...item.data,
                          label: selectedLabel
                        }
                      } : item))
                    }}
                  >
                    {agents.length === 0 ? (
                      <MenuItem value={node.data.label}>{node.data.label}</MenuItem>
                    ) : (
                      agents.map((agent) => (
                        <MenuItem key={agent.id} value={agent.name}>
                          {agent.name}
                        </MenuItem>
                      ))
                    )}
                  </Select>
                </FormControl>
              ))}
            </Stack>
          </Box>
        )}

        <Stack direction="row" spacing={2}>
          <Button variant="contained" onClick={addNode}>
            Add Agent Node
          </Button>

          <Button
            variant="outlined"
            onClick={saveWorkflow}
          >
            Save Workflow
          </Button>

          <Button
            variant="contained"
            color="secondary"
            onClick={runWorkflow}
          >
            Run Workflow
          </Button>
        </Stack>
      </Stack>

      <div
        style={{
          height: '500px',
          border: '1px solid #ddd',
          borderRadius: '20px'
        }}
      >
        <ReactFlow
          nodes={nodes}
          edges={edges}
          onNodesChange={onNodesChange}
          onEdgesChange={onEdgesChange}
          onConnect={onConnect}
          fitView
        >
          <Background />
          <Controls />
        </ReactFlow>
      </div>
    </div>
  )
}