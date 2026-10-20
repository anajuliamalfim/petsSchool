
<script setup>
import { onMounted, ref } from 'vue';
import { RouterLink } from 'vue-router';

const API_URL = 'http://localhost:3000';

const pets = ref([]);
const tutores = ref([]);
const carregando = ref(false);
const erro = ref('');

async function carregarDados() {
  carregando.value = true;
  erro.value = '';

  try {
    const [resPets, resTutores] = await Promise.all([
      fetch(`${API_URL}/pets`),
      fetch(`${API_URL}/tutores`),
    ]);

    if (!resPets.ok || !resTutores.ok) {
      throw new Error('Não foi possível carregar os dados.');
    }

    pets.value = await resPets.json();
    tutores.value = await resTutores.json();
  } catch (e) {
    erro.value = e.message;
  } finally {
    carregando.value = false;
  }
}

function nomeDoTutor(tutorId) {
  const tutor = tutores.value.find(
    (item) => String(item.id) === String(tutorId)
  );

  return tutor ? tutor.nome : 'Tutor não encontrado';
}

async function excluirPet(id) {
  const confirmou = window.confirm(
    'Deseja realmente excluir este pet?'
  );

  if (!confirmou) return;

  try {
    const resposta = await fetch(`${API_URL}/pets/${id}`, {
      method: 'DELETE',
    });

    if (!resposta.ok) {
      throw new Error('Não foi possível excluir o pet.');
    }

    await carregarDados();
  } catch (e) {
    erro.value = e.message;
  }
}

onMounted(carregarDados);
</script>

<template>
  <div>
    <header class="d-flex justify-content-between align-items-center
                   flex-wrap gap-3 mb-4">
      <div>
        <h1 class="h2 fw-bold">Listagem de Pets</h1>
        <p class="text-secondary mb-0">
          Pets cadastrados no sistema.
        </p>
      </div>

      <div class="d-flex gap-2">
        <RouterLink to="/tutores" class="btn btn-outline-primary">
          Tutores
        </RouterLink>
        <RouterLink to="/pets/novo" class="btn btn-success">
          Novo Pet
        </RouterLink>
      </div>
    </header>

    <div v-if="erro" class="alert alert-danger">
      {{ erro }}
    </div>

    <div v-if="carregando" class="alert alert-info">
      Carregando pets...
    </div>

    <div v-else class="table-responsive">
      <table class="table table-striped table-hover align-middle">
        <thead class="table-dark">
          <tr>
            <th>ID</th>
            <th>Nome</th>
            <th>Espécie</th>
            <th>Tutor</th>
            <th>Ações</th>
          </tr>
        </thead>

        <tbody>
          <tr v-for="pet in pets" :key="pet.id">
            <td>{{ pet.id }}</td>
            <td>{{ pet.nome }}</td>
            <td>{{ pet.especie }}</td>
            <td>{{ nomeDoTutor(pet.tutorId) }}</td>
            <td>
              <div class="d-flex gap-2">
                <RouterLink
                  :to="`/pets/${pet.id}`"
                  class="btn btn-sm btn-primary"
                >
                  Detalhes
                </RouterLink>

                <button
                  type="button"
                  class="btn btn-sm btn-danger"
                  @click="excluirPet(pet.id)"
                >
                  Excluir
                </button>
              </div>
            </td>
          </tr>

          <tr v-if="pets.length === 0">
            <td colspan="5" class="text-center py-4">
              Nenhum pet cadastrado.
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
